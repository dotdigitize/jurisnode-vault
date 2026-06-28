# Case Study

SPDX-License-Identifier: Apache-2.0

## Context

JurisNode Vault examines how a legal document analysis workflow can be built around local processing, inspectable storage, and explicit professional responsibility boundaries. The project is intentionally scoped as a prototype: it demonstrates ingestion, chunking, retrieval, local model integration, and frontend review flows without claiming production readiness or legal reliability.

## Problem

Attorneys and legal technologists often need to evaluate AI document workflows without sending sensitive material to hosted services. A useful prototype should be understandable, runnable on local hardware, and clear about its limits. It should also avoid implying that AI-generated summaries or answers are legal advice.

## Technical Approach

The backend uses FastAPI and SQLite. Documents are stored locally, split into chunks, and indexed with deterministic local vectors so the test suite and retrieval path work without network access. Ollama integration is isolated behind a small client for local model experimentation. The frontend provides a compact workflow for uploading text, browsing indexed documents, asking questions, and inspecting retrieval context.

## Data Boundary

The repository ships only fictional dummy legal files. By default, there are no external LLM provider calls, no hosted API keys, and no cloud storage requirement. The local privacy boundary depends on the user keeping the backend, SQLite database, Ollama service, and documents on trusted local hardware.

## Security and Compliance Boundaries

The application does not expose raw SQL endpoints, shell execution, or a Python execution sandbox. It is still not a complete security or compliance system. Authentication, authorization, encryption, audit logging, retention workflows, deletion guarantees, and firm-specific governance require separate review before any confidential or privileged material is used.

## Results

The prototype provides a concrete, inspectable baseline for local legal document retrieval. It can help a legal team evaluate workflow fit, model behavior, UI needs, and engineering risks before deciding whether to build a private internal tool.

## Current Limitations

- Retrieval and ranking are intentionally simple.
- SQLite is unencrypted by default.
- No built-in authentication or multi-user permission model exists.
- Plain text is the primary supported document format.
- Local model outputs may be inaccurate, incomplete, hallucinated, outdated, or jurisdictionally wrong.
- Attorneys must verify every output independently.
