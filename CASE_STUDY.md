# Case Study

JurisNode Vault demonstrates a local document intelligence architecture for sensitive-text workflows. The prototype separates the desktop interface, local API layer, persistent case memory, retrieval logic, and local model calls so each part can be tested independently.

The backend stores source text and chunks in SQLite, which keeps the demo easy to inspect and reset. Retrieval combines keyword scoring with optional vector similarity. If Ollama or the embedding model is unavailable, ingestion and queries continue with keyword retrieval and a clear warning.

The query path is intentionally grounded. A user question is matched against stored chunks, the selected source excerpts are placed into the local model prompt, and the answer includes source chunks. The system message instructs the model not to speculate or provide legal advice.

This repository uses synthetic legal-style documents only. It is designed to demonstrate engineering decisions around local AI orchestration, not to process real client material or replace professional legal review.
