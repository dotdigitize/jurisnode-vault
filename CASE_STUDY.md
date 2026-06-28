# Case Study

## Context

JurisNode Vault explores a local workflow for reviewing a small set of fictional legal documents. The prototype focuses on indexing, retrieval, traceability, and clear boundaries around what the system can and cannot do.

## Approach

The backend stores matters, documents, chunks, and chat history in SQLite. Documents are chunked and embedded with a deterministic local token-vector method so the repository works without network access or model downloads. Ollama integration is isolated behind a small client and can be enabled for local generation.

The frontend exposes the core workflow: ingest text, inspect indexed documents, ask a question, and review the retrieval log used to ground the answer.

## Constraints

- Dummy documents only.
- Local Ollama only for model calls.
- No external APIs.
- No raw SQL tools exposed to users.
- No Python execution sandbox or dynamic code execution.
- No legal advice claims.

## Current Limits

The retrieval layer is intentionally simple and does not replace production embeddings, ranking, document parsing, audit controls, or legal review. It is suitable for local prototyping and testable engineering discussion.

