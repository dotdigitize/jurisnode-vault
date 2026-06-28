# Security Notes

## Local Boundary

JurisNode Vault is designed for offline local operation. The backend does not require external LLM APIs and does not expect API keys. Ollama requests go to the configured local base URL.

## Data Handling

The sample data is fictional. Real legal documents should not be used without a broader review of storage, encryption, access control, retention, audit logging, and professional responsibility requirements.

## Execution Model

The application does not provide a Python execution sandbox, shell execution endpoint, SQL console, or raw SQL tool. User actions are limited to document ingestion and document-grounded querying.

## Current Prototype Risks

- SQLite data is unencrypted by default.
- Authentication is not implemented.
- Uploaded text is stored as provided.
- Retrieval uses a simple deterministic embedding method intended for prototype use.
- Ollama model behavior depends on the locally installed model.

