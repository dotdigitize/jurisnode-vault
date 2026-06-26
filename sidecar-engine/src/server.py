from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .config import Settings, get_settings
from .database import Database
from .document_processor import chunk_text, clean_text
from .ollama_client import OllamaClient
from .retrieval import RetrievedChunk, hybrid_rank


settings = get_settings()
database = Database(settings.database_path)
ollama = OllamaClient(settings.ollama_base_url)


@asynccontextmanager
async def lifespan(_: FastAPI):
    await database.initialize()
    yield


app = FastAPI(title="JurisNode Vault Sidecar", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "tauri://localhost",
        "http://tauri.localhost",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class CaseCreate(BaseModel):
    case_name: str = Field(min_length=1, max_length=160)


class CaseOut(BaseModel):
    id: int
    case_name: str
    created_at: str


class IngestRequest(BaseModel):
    case_id: int
    filename: str = Field(min_length=1, max_length=240)
    title: str = Field(min_length=1, max_length=240)
    text: str = Field(min_length=1)


class IngestResponse(BaseModel):
    document_id: int
    chunks_created: int
    embedding_status: str
    warnings: list[str]


class QueryRequest(BaseModel):
    case_id: int
    question: str = Field(min_length=1, max_length=4000)


class SourceChunk(BaseModel):
    document_id: int
    filename: str
    chunk_index: int
    content: str
    score: float


class TrajectoryStep(BaseModel):
    step: str
    detail: str
    status: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceChunk]
    trajectory: list[TrajectoryStep]


async def require_case(case_id: int) -> None:
    if not await database.case_exists(case_id):
        raise HTTPException(status_code=404, detail="Case not found")


def source_to_dict(source: RetrievedChunk) -> dict[str, Any]:
    return {
        "document_id": source.document_id,
        "filename": source.filename,
        "chunk_index": source.chunk_index,
        "content": source.content,
        "score": source.score,
    }


@app.get("/health")
async def health() -> dict[str, Any]:
    await database.initialize()
    required = [settings.root_model, settings.worker_model, settings.embed_model]
    ollama_status, models, warnings = await ollama.health_for(required)
    return {
        "status": "ok" if ollama_status == "available" and not warnings else "degraded",
        "database": "ok",
        "ollama": ollama_status,
        "models": models,
        "warnings": warnings,
    }


@app.get("/api/models")
async def models() -> dict[str, Any]:
    _, model_states, warnings = await ollama.health_for([settings.root_model, settings.worker_model, settings.embed_model])
    return {"configured": model_states, "warnings": warnings}


@app.post("/api/cases", response_model=CaseOut)
async def create_case(payload: CaseCreate) -> dict[str, Any]:
    return await database.create_case(payload.case_name.strip())


@app.post("/api/ingest", response_model=IngestResponse)
async def ingest(payload: IngestRequest) -> dict[str, Any]:
    await require_case(payload.case_id)
    text = clean_text(payload.text)
    chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        raise HTTPException(status_code=400, detail="Document did not contain usable text")

    document = await database.add_document(payload.case_id, payload.filename, payload.title, text)
    embeddings: list[list[float] | None] = []
    warnings: list[str] = []
    embedding_status = "available"
    for chunk in chunks:
        try:
            embeddings.append(await ollama.embed(settings.embed_model, chunk))
        except Exception as exc:
            embeddings.append(None)
            embedding_status = "fallback_keyword"
            if not warnings:
                warnings.append(f"Embedding generation failed; keyword retrieval remains available: {exc}")
    await database.add_chunks(int(document["id"]), payload.case_id, chunks, embeddings)
    return {
        "document_id": int(document["id"]),
        "chunks_created": len(chunks),
        "embedding_status": embedding_status,
        "warnings": warnings,
    }


@app.post("/api/query", response_model=QueryResponse)
async def query(payload: QueryRequest) -> dict[str, Any]:
    await require_case(payload.case_id)
    trajectory = [TrajectoryStep(step="case", detail=f"Loaded case {payload.case_id}", status="ok")]
    await database.add_history(payload.case_id, "user", payload.question)

    query_embedding: list[float] | None = None
    try:
        query_embedding = await ollama.embed(settings.embed_model, payload.question)
        trajectory.append(TrajectoryStep(step="embedding", detail=f"Embedded query with {settings.embed_model}", status="ok"))
    except Exception as exc:
        trajectory.append(TrajectoryStep(step="embedding", detail=f"Using keyword retrieval fallback: {exc}", status="warning"))

    rows = await database.list_chunks(payload.case_id)
    sources = hybrid_rank(payload.question, rows, query_embedding=query_embedding)
    trajectory.append(TrajectoryStep(step="retrieval", detail=f"Selected {len(sources)} source chunks", status="ok"))

    context = "\n\n".join(
        f"Source {index + 1}: {source.filename} chunk {source.chunk_index}\n{source.content}"
        for index, source in enumerate(sources)
    )
    if not context:
        answer = (
            "No relevant demo document chunks were found for this question. "
            "This is not legal advice and is based only on the provided demo documents."
        )
        trajectory.append(TrajectoryStep(step="generation", detail="Skipped model call because no sources were found", status="warning"))
    else:
        prompt = (
            "You are assisting with an offline legal document analysis prototype. "
            "Answer only from the provided source excerpts. Do not provide legal advice, do not speculate, "
            "and identify uncertainty when the documents do not answer the question.\n\n"
            f"{context}\n\nQuestion: {payload.question}\n\n"
            "End with: This is not legal advice and is based only on the provided demo documents."
        )
        try:
            answer = await ollama.chat(settings.root_model, [{"role": "user", "content": prompt}])
            if "not legal advice" not in answer.lower():
                answer = f"{answer}\n\nThis is not legal advice and is based only on the provided demo documents."
            trajectory.append(TrajectoryStep(step="generation", detail=f"Generated answer with {settings.root_model}", status="ok"))
        except Exception as exc:
            source_summary = "\n".join(f"- {source.filename} chunk {source.chunk_index}" for source in sources)
            answer = (
                "The local generation model was unavailable. Retrieved source chunks are:\n"
                f"{source_summary}\n\n"
                "This is not legal advice and is based only on the provided demo documents."
            )
            trajectory.append(TrajectoryStep(step="generation", detail=f"Model unavailable: {exc}", status="warning"))

    trajectory_dicts = [step.model_dump() for step in trajectory]
    await database.add_history(payload.case_id, "assistant", answer, trajectory_dicts)
    return {
        "answer": answer,
        "sources": [source_to_dict(source) for source in sources],
        "trajectory": trajectory_dicts,
    }


@app.get("/api/cases/{case_id}/history")
async def history(case_id: int) -> dict[str, Any]:
    await require_case(case_id)
    return {"history": await database.list_history(case_id)}


@app.get("/api/cases/{case_id}/documents")
async def documents(case_id: int) -> dict[str, Any]:
    await require_case(case_id)
    return {"documents": await database.list_documents(case_id)}
