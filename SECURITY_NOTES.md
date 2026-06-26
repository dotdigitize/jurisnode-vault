# Security Notes

JurisNode Vault is a local engineering prototype. It is not a legal advice product and must not be used as a substitute for an attorney.

- The repository includes only dummy legal sample files.
- The backend is designed for `127.0.0.1` local development.
- No paid APIs or external model providers are used.
- Ollama calls are made to a configurable local endpoint.
- The API does not expose raw SQL.
- The API does not expose arbitrary Python execution.
- SQLite files and `.env` files are ignored by Git.

Any controlled execution patterns added in the future should be documented as experimental developer tooling, not a security boundary. Real client data, privileged documents, or confidential records require a separate threat model and security review before use.
