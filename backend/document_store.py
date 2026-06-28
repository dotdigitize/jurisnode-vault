from __future__ import annotations

import hashlib
import json
import math
import re
import uuid
from collections import Counter
from pathlib import Path
from typing import Iterable

from .config import settings
from .database import get_connection, init_db


TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_'-]+")


def tokenize(text: str) -> list[str]:
    return [match.group(0).lower() for match in TOKEN_RE.finditer(text)]


def chunk_text(text: str, max_words: int = 140) -> list[str]:
    words = text.split()
    if not words:
        return []
    return [" ".join(words[index : index + max_words]) for index in range(0, len(words), max_words)]


def embed_text(text: str) -> dict[str, float]:
    counts = Counter(tokenize(text))
    norm = math.sqrt(sum(value * value for value in counts.values())) or 1.0
    return {key: value / norm for key, value in counts.items()}


def cosine(left: dict[str, float], right: dict[str, float]) -> float:
    if not left or not right:
        return 0.0
    smaller, larger = (left, right) if len(left) < len(right) else (right, left)
    return sum(value * larger.get(key, 0.0) for key, value in smaller.items())


def stable_document_id(case_id: str, title: str, content: str) -> str:
    digest = hashlib.sha256(f"{case_id}\0{title}\0{content}".encode("utf-8")).hexdigest()
    return digest[:24]


def ingest_document(
    title: str,
    content: str,
    case_id: str | None = None,
    source_path: str | None = None,
) -> dict:
    clean_title = title.strip() or "Untitled document"
    clean_content = content.strip()
    if not clean_content:
        raise ValueError("Document content is required.")

    init_db()
    active_case_id = case_id or settings.default_case_id
    document_id = stable_document_id(active_case_id, clean_title, clean_content)

    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO cases (id, name, description)
            VALUES (?, ?, ?)
            """,
            (active_case_id, "Demo Matter", "Dummy legal documents for offline analysis."),
        )
        connection.execute(
            """
            INSERT OR REPLACE INTO documents (id, case_id, title, source_path, content)
            VALUES (?, ?, ?, ?, ?)
            """,
            (document_id, active_case_id, clean_title, source_path, clean_content),
        )
        connection.execute("DELETE FROM chunks WHERE document_id = ?", (document_id,))
        chunks = chunk_text(clean_content)
        for index, chunk in enumerate(chunks):
            chunk_id = f"{document_id}-{index}"
            connection.execute(
                """
                INSERT INTO chunks (id, document_id, case_id, chunk_index, content, embedding)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (chunk_id, document_id, active_case_id, index, chunk, json.dumps(embed_text(chunk))),
            )

    return {"id": document_id, "case_id": active_case_id, "title": clean_title, "chunks": len(chunks)}


def ingest_file(path: Path, case_id: str | None = None) -> dict:
    return ingest_document(
        title=path.name,
        content=path.read_text(encoding="utf-8"),
        case_id=case_id,
        source_path=str(path),
    )


def seed_from_directory(directory: Path | None = None, case_id: str | None = None) -> list[dict]:
    source = directory or settings.sample_documents_dir
    if not source.exists():
        raise FileNotFoundError(f"Sample document directory does not exist: {source}")
    return [ingest_file(path, case_id=case_id) for path in sorted(source.glob("*.txt"))]


def list_documents(case_id: str | None = None) -> list[dict]:
    init_db()
    params: tuple[str, ...] = ()
    where = ""
    if case_id:
        where = "WHERE d.case_id = ?"
        params = (case_id,)
    with get_connection() as connection:
        rows = connection.execute(
            f"""
            SELECT d.id, d.case_id, d.title, d.source_path, d.created_at, COUNT(c.id) AS chunk_count
            FROM documents d
            LEFT JOIN chunks c ON c.document_id = d.id
            {where}
            GROUP BY d.id
            ORDER BY d.created_at DESC, d.title ASC
            """,
            params,
        ).fetchall()
    return [dict(row) for row in rows]


def get_document(document_id: str) -> dict | None:
    init_db()
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT id, case_id, title, source_path, content, created_at
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()
    return dict(row) if row else None


def search_chunks(query: str, case_id: str | None = None, limit: int | None = None) -> list[dict]:
    init_db()
    active_case_id = case_id or settings.default_case_id
    query_embedding = embed_text(query)
    max_results = limit or settings.max_context_chunks
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT c.id, c.document_id, c.chunk_index, c.content, c.embedding, d.title
            FROM chunks c
            JOIN documents d ON d.id = c.document_id
            WHERE c.case_id = ?
            """,
            (active_case_id,),
        ).fetchall()

    ranked = []
    for row in rows:
        score = cosine(query_embedding, json.loads(row["embedding"]))
        if score > 0:
            ranked.append(
                {
                    "chunk_id": row["id"],
                    "document_id": row["document_id"],
                    "document_title": row["title"],
                    "chunk_index": row["chunk_index"],
                    "content": row["content"],
                    "score": round(score, 4),
                }
            )
    return sorted(ranked, key=lambda item: item["score"], reverse=True)[:max_results]


def save_chat_history(case_id: str, question: str, answer: str, retrieval_log: Iterable[dict]) -> dict:
    init_db()
    history_id = str(uuid.uuid4())
    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO cases (id, name, description)
            VALUES (?, ?, ?)
            """,
            (case_id, case_id, "Local matter created from chat history."),
        )
        connection.execute(
            """
            INSERT INTO chat_history (id, case_id, question, answer, retrieval_log)
            VALUES (?, ?, ?, ?, ?)
            """,
            (history_id, case_id, question, answer, json.dumps(list(retrieval_log))),
        )
    return {"id": history_id, "case_id": case_id, "question": question, "answer": answer}


def get_history(case_id: str) -> list[dict]:
    init_db()
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, case_id, question, answer, retrieval_log, created_at
            FROM chat_history
            WHERE case_id = ?
            ORDER BY created_at DESC
            """,
            (case_id,),
        ).fetchall()
    history = []
    for row in rows:
        item = dict(row)
        item["retrieval_log"] = json.loads(item["retrieval_log"])
        history.append(item)
    return history


def build_grounded_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return (
            "No matching dummy documents were found. This prototype only summarizes local "
            "sample materials and does not provide legal advice."
        )

    lines = [
        "Based on the locally indexed dummy documents, the strongest matching passages are:"
    ]
    for index, chunk in enumerate(chunks, start=1):
        excerpt = chunk["content"][:360].strip()
        if len(chunk["content"]) > 360:
            excerpt += "..."
        lines.append(f"{index}. {chunk['document_title']} (score {chunk['score']}): {excerpt}")
    lines.append(
        "This is an offline analysis aid for dummy documents only, not a legal advice system."
    )
    return "\n".join(lines)
