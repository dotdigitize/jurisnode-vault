import json
from contextlib import asynccontextmanager
from pathlib import Path
from collections.abc import AsyncIterator
from typing import Any

import aiosqlite


SCHEMA = """
CREATE TABLE IF NOT EXISTS cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    title TEXT NOT NULL,
    text TEXT NOT NULL,
    character_count INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(case_id) REFERENCES cases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    case_id INTEGER NOT NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding_json TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE,
    FOREIGN KEY(case_id) REFERENCES cases(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS case_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    trajectory_json TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(case_id) REFERENCES cases(id) ON DELETE CASCADE
);
"""


class Database:
    def __init__(self, path: Path):
        self.path = Path(path)

    async def connect(self) -> aiosqlite.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        db = await aiosqlite.connect(self.path)
        db.row_factory = aiosqlite.Row
        await db.execute("PRAGMA foreign_keys = ON")
        return db

    @asynccontextmanager
    async def connection(self) -> AsyncIterator[aiosqlite.Connection]:
        db = await self.connect()
        try:
            yield db
        finally:
            await db.close()

    async def initialize(self) -> None:
        async with self.connection() as db:
            await db.executescript(SCHEMA)
            await db.commit()

    async def create_case(self, case_name: str) -> dict[str, Any]:
        async with self.connection() as db:
            cursor = await db.execute("INSERT INTO cases (case_name) VALUES (?)", (case_name,))
            await db.commit()
            row = await db.execute_fetchall("SELECT * FROM cases WHERE id = ?", (cursor.lastrowid,))
            return dict(row[0])

    async def case_exists(self, case_id: int) -> bool:
        async with self.connection() as db:
            rows = await db.execute_fetchall("SELECT id FROM cases WHERE id = ?", (case_id,))
            return bool(rows)

    async def add_document(self, case_id: int, filename: str, title: str, text: str) -> dict[str, Any]:
        async with self.connection() as db:
            cursor = await db.execute(
                """
                INSERT INTO documents (case_id, filename, title, text, character_count)
                VALUES (?, ?, ?, ?, ?)
                """,
                (case_id, filename, title, text, len(text)),
            )
            await db.commit()
            rows = await db.execute_fetchall("SELECT * FROM documents WHERE id = ?", (cursor.lastrowid,))
            return dict(rows[0])

    async def add_chunks(
        self, document_id: int, case_id: int, chunks: list[str], embeddings: list[list[float] | None]
    ) -> None:
        records = [
            (
                document_id,
                case_id,
                index,
                content,
                json.dumps(embeddings[index]) if embeddings[index] is not None else None,
            )
            for index, content in enumerate(chunks)
        ]
        async with self.connection() as db:
            await db.executemany(
                """
                INSERT INTO chunks (document_id, case_id, chunk_index, content, embedding_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                records,
            )
            await db.commit()

    async def list_documents(self, case_id: int) -> list[dict[str, Any]]:
        async with self.connection() as db:
            rows = await db.execute_fetchall(
                """
                SELECT id, case_id, filename, title, character_count, created_at
                FROM documents WHERE case_id = ? ORDER BY created_at DESC, id DESC
                """,
                (case_id,),
            )
            return [dict(row) for row in rows]

    async def list_chunks(self, case_id: int) -> list[dict[str, Any]]:
        async with self.connection() as db:
            rows = await db.execute_fetchall(
                """
                SELECT chunks.id, chunks.document_id, chunks.case_id, chunks.chunk_index,
                       chunks.content, chunks.embedding_json, documents.filename
                FROM chunks
                JOIN documents ON documents.id = chunks.document_id
                WHERE chunks.case_id = ?
                """,
                (case_id,),
            )
            return [dict(row) for row in rows]

    async def add_history(
        self, case_id: int, role: str, content: str, trajectory: list[dict[str, str]] | None = None
    ) -> None:
        async with self.connection() as db:
            await db.execute(
                "INSERT INTO case_history (case_id, role, content, trajectory_json) VALUES (?, ?, ?, ?)",
                (case_id, role, content, json.dumps(trajectory or [])),
            )
            await db.commit()

    async def list_history(self, case_id: int) -> list[dict[str, Any]]:
        async with self.connection() as db:
            rows = await db.execute_fetchall(
                "SELECT id, case_id, role, content, trajectory_json, created_at FROM case_history WHERE case_id = ? ORDER BY id",
                (case_id,),
            )
            return [dict(row) for row in rows]
