# Desktop App Plan

## Goal

Package JurisNode Vault as a local desktop application while keeping the backend, database, and Ollama runtime on the user's machine.

## Proposed Shape

- Keep FastAPI as the local service boundary.
- Build the Vite frontend as static assets.
- Use a desktop shell such as Tauri to launch or connect to the local backend.
- Store SQLite data under an application data directory rather than the repository root.
- Detect Ollama availability and surface model status in the UI.

## Packaging Notes

The desktop package should not bundle real client documents or hosted API credentials. Model downloads should remain an explicit local setup step because model size and licensing vary by environment.

## Open Engineering Items

- Backend process lifecycle and port allocation.
- Log file location and rotation.
- Database migration strategy.
- Import/export format for local matters.
- Signed builds for each target platform.

