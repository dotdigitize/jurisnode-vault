# Ollama Setup

## Install

Install Ollama from the official distribution for your platform, then start the local service. The backend expects Ollama at:

```text
http://localhost:11434
```

## Models

The default environment file references:

```env
CHAT_MODEL=gemma4:e4b
WORKER_MODEL=gemma4:e2b
EMBED_MODEL=embeddinggemma:latest
```

Pull models with:

```bash
ollama pull gemma4:e4b
ollama pull gemma4:e2b
ollama pull embeddinggemma:latest
```

If a model name is not available in your Ollama installation, update `.env` with an installed local model. The backend continues to serve deterministic retrieval answers when Ollama is not running.

