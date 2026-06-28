# Security Notes

SPDX-License-Identifier: Apache-2.0

## Local-Only Default

JurisNode Vault is designed for local-only operation by default. The backend should be run on `127.0.0.1`, Ollama should run locally, and the SQLite database and documents should remain on trusted local hardware.

## Data Scope

The repository includes dummy data only. Included legal files are fictional and are provided for testing, demonstration, and local development.

Do not run the system with privileged, confidential, regulated, or client-identifying documents until the deployment has been reviewed for security, privacy, professional responsibility, and firm policy requirements.

## API and Database Boundary

The application does not provide raw SQL endpoints, a SQL console, shell execution, or arbitrary code execution. Database access uses application code and parameterized queries.

## User Responsibilities

Users are responsible for encryption, access control, host security, filesystem permissions, backups, deletion, retention policies, audit logging, and endpoint hardening. SQLite is unencrypted by default.

## Public Exposure Risk

Do not expose the backend, frontend, Ollama service, or database to the public internet without a security review. Public exposure can create confidentiality, privilege, privacy, model abuse, and unauthorized access risks.

## Model Risk

Local model output can be inaccurate, incomplete, hallucinated, outdated, or jurisdictionally wrong. Attorneys must verify every output before using it for any legal or professional purpose.
