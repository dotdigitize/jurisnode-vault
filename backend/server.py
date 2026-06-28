from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .config import settings
from .database import init_db
from .document_store import (
    build_grounded_answer,
    get_document,
    get_history,
    ingest_document,
    list_documents,
    save_chat_history,
    search_chunks,
)
from .ollama_client import OllamaClient


class IngestRequest(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)
    case_id: str = settings.default_case_id


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1)
    case_id: str = settings.default_case_id
    use_llm: bool = False


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
ollama = OllamaClient()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    status = await ollama.health()
    return {
        "status": "ok",
        "app": settings.app_name,
        "offline_first": True,
        "ollama": status,
    }


@app.get("/models")
async def models() -> dict:
    return {
        "configured": {
            "chat_model": settings.chat_model,
            "worker_model": settings.worker_model,
            "embed_model": settings.embed_model,
        },
        "available": await ollama.list_models(),
    }


@app.post("/api/ingest")
def ingest(payload: IngestRequest) -> dict:
    try:
        return ingest_document(payload.title, payload.content, payload.case_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/documents")
def documents(case_id: str | None = None) -> dict:
    return {"documents": list_documents(case_id)}


@app.get("/api/documents/{document_id}")
def document(document_id: str) -> dict:
    item = get_document(document_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return item


@app.post("/api/query")
async def query(payload: QueryRequest) -> dict:
    chunks = search_chunks(payload.question, payload.case_id)
    answer = build_grounded_answer(payload.question, chunks)

    if payload.use_llm and chunks:
        context = "\n\n".join(chunk["content"] for chunk in chunks)
        prompt = (
            "You are JurisNode Vault, an offline prototype for dummy legal documents only. "
            "Do not provide legal advice. Use only this context.\n\n"
            f"Context:\n{context}\n\nQuestion: {payload.question}\nAnswer:"
        )
        try:
            answer = await ollama.generate(prompt)
        except Exception:
            answer = build_grounded_answer(payload.question, chunks)

    record = save_chat_history(payload.case_id, payload.question, answer, chunks)
    return {"answer": answer, "retrieval_log": chunks, "history_id": record["id"]}


@app.get("/api/history/{case_id}")
def history(case_id: str) -> dict:
    return {"history": get_history(case_id)}
