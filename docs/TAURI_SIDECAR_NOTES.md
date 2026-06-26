# Tauri Sidecar Notes

The repository includes a Tauri 2 structure and shell plugin dependency. The Python backend is currently run as a local development sidecar process with:

```bash
cd sidecar-engine
source .venv/bin/activate
uvicorn src.server:app --host 127.0.0.1 --port 8080 --reload
```

Production packaging should build platform-specific Python sidecar binaries and register them in `src-tauri/tauri.conf.json`. The GitHub Actions workflow is a future Windows packaging path and is intentionally separate from Ubuntu test and build checks.
