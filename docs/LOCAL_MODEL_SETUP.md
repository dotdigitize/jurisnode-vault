# Local Model Setup

JurisNode Vault uses Ollama through local HTTP APIs.

Default `.env` values:

```env
ROOT_MODEL=deepseek-r1:14b
WORKER_MODEL=llama3.1:8b
EMBED_MODEL=nomic-embed-text
OLLAMA_BASE_URL=http://localhost:11434
```

Pull the default models:

```bash
ollama pull deepseek-r1:14b
ollama pull llama3.1:8b
ollama pull nomic-embed-text
ollama list
```

If a model is missing, `/health` returns a degraded status with model warnings instead of crashing.
