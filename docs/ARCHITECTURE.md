# Architecture

JurisNode Vault has four main layers:

1. React/Vite frontend for case setup, document intake, chat, sources, and trajectory display.
2. Tauri 2 desktop wrapper for local desktop packaging.
3. FastAPI Python sidecar for document processing, retrieval, SQLite access, and Ollama orchestration.
4. SQLite and Ollama as local persistence and model services.

The frontend communicates with the backend over localhost. The backend initializes SQLite on startup, accepts text ingestion, cleans whitespace, creates chunks, and attempts to store Ollama embeddings. Failed embeddings do not stop ingestion.

Queries use keyword scoring plus optional vector similarity. The selected chunks are included in a grounded prompt for the configured root model. The response includes sources and a notice that it is not legal advice.

The Tauri sidecar packaging is represented conceptually in this prototype. Platform-specific sidecar binaries should be built in later release work rather than forced from the Ubuntu development environment.
