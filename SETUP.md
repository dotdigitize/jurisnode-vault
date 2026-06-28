# Setup

## Backend

Create a Python environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Seed the local SQLite database from the fictional documents:

```bash
python -m backend.seed_data
```

Run the API:

```bash
uvicorn backend.server:app --reload
```

## Frontend

Install Node dependencies and start Vite:

```bash
npm install
npm run dev
```

## Local Models

Ollama is optional for deterministic retrieval responses, but useful when testing local generation. Install Ollama, pull the configured models, and keep it running on `http://localhost:11434`.

The app does not use hosted model APIs.

