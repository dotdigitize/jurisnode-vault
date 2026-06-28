# Architecture

## Overview

JurisNode Vault has three runtime parts:

- React TypeScript frontend served by Vite.
- FastAPI backend exposing document, retrieval, model, and chat endpoints.
- SQLite database for local persistence.

Ollama is treated as a local optional dependency. The retrieval path works without it so the repository remains testable on a clean machine.

## Backend Flow

1. `/api/ingest` accepts a title and text body.
2. The document is stored in `documents`.
3. Text is split into chunks and each chunk receives a deterministic token-vector embedding.
4. `/api/query` embeds the user question, ranks local chunks by cosine similarity, and returns a grounded answer plus retrieval log.
5. Query and answer records are written to `chat_history`.

The backend uses parameterized SQLite queries only. It does not expose SQL execution to the frontend.

## Data Model

- `cases`: local matters.
- `documents`: original text records.
- `chunks`: retrieval units with serialized local embeddings.
- `chat_history`: question, answer, and retrieval trace.

## Frontend Flow

The UI has document intake, document library, chat, retrieval log, API status, model status, and external API status indicators. The app calls the local API on `http://localhost:8000` by default.

