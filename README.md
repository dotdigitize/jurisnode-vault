# JurisNode Vault

JurisNode Vault is an offline local LLM desktop prototype for private legal document analysis using Tauri, React, FastAPI, SQLite, Ollama, and dummy legal sample files. It is an engineering prototype and research lab, not a legal advice product.

## Features

- Local React and Tauri desktop shell structure.
- FastAPI sidecar for health checks, case memory, ingestion, retrieval, and grounded query responses.
- SQLite tables for cases, documents, chunks, embeddings, and chat history.
- Ollama integration for local model discovery, embeddings, and chat generation.
- Keyword retrieval fallback when Ollama or an embedding model is unavailable.
- Dummy legal text samples only.

## Architecture

The Vite frontend talks to a local FastAPI sidecar on `127.0.0.1:8080`. The backend stores documents in SQLite, chunks text, optionally embeds chunks through Ollama, ranks chunks with hybrid keyword/vector retrieval, and asks a configured local chat model to answer from retrieved excerpts.

## Local Model Setup

Install Ollama and pull the default models:

```bash
ollama pull deepseek-r1:14b
ollama pull llama3.1:8b
ollama pull nomic-embed-text
curl http://localhost:11434/api/tags
```

Model names are configurable in `.env`.

## Installation

```bash
npm install
cd sidecar-engine
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Backend Setup

```bash
cd sidecar-engine
source .venv/bin/activate
uvicorn src.server:app --host 127.0.0.1 --port 8080 --reload
```

## Frontend Setup

```bash
npm run dev
```

For the desktop shell:

```bash
npm run tauri dev
```

## Testing

```bash
cd sidecar-engine
source .venv/bin/activate
python -m pytest
cd ..
npm run build
```

Backend tests mock or bypass Ollama so they do not require local models.

## Example Workflow

1. Start Ollama if local generation is desired.
2. Start the FastAPI sidecar.
3. Start the Vite frontend or Tauri dev shell.
4. Create a case name.
5. Ingest `.txt` files from `sample_documents/`.
6. Ask a question and review answer sources and trajectory steps.

## Security Notes

This prototype is local-first and uses dummy data. It does not expose raw SQL, does not include arbitrary Python execution endpoints, and does not call paid APIs or external model providers. It should not be used with real client data without a separate security review.

## Project Structure

See `docs/ARCHITECTURE.md` and `docs/DATA_MODEL.md` for the full layout.

## Roadmap

- Package a Python sidecar binary per platform.
- Add richer document parsing after a safe file handling review.
- Add deterministic citation formatting.
- Add screenshot-driven UI regression checks.
