# JurisNode Vault

JurisNode Vault is an offline-first prototype for analyzing dummy legal document sets with a local FastAPI backend, SQLite storage, and an optional local Ollama model. It is designed to run without external APIs and without sending document text to hosted services.

The system indexes plain-text sample documents, splits them into retrieval chunks, and answers questions using local retrieval. When Ollama is available, the backend can call a configured local chat model, but the default API query path returns a deterministic grounded response so tests and demos work offline.

This project is not a legal advice system. It uses fictional sample material only.

## Repository Layout

- `backend/` FastAPI application, SQLite schema, retrieval store, Ollama client, and seed script.
- `frontend/` React TypeScript Vite application.
- `sample_documents/` fictional legal matter notes used for seeding.
- `tests/` pytest coverage for database setup, document retrieval, and API health.
- `docs/` architecture, security, desktop packaging, and Ollama setup notes.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m backend.seed_data
uvicorn backend.server:app --reload
```

In another shell:

```bash
npm install
npm run dev
```

The API runs on `http://localhost:8000` and the Vite app runs on `http://localhost:5173`.

## Verification

```bash
python -m pytest
npm run build
```

## Configuration

Copy `.env.example` to `.env` if you want to change local model names or paths. The default Ollama settings are:

```env
CHAT_MODEL=gemma4:e4b
WORKER_MODEL=gemma4:e2b
EMBED_MODEL=embeddinggemma:latest
OLLAMA_BASE_URL=http://localhost:11434
```

No external LLM provider keys are used or expected.

