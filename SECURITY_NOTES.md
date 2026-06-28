# Security Notes

SPDX-License-Identifier: Apache-2.0

JurisNode Vault is a local engineering prototype for fictional dummy legal documents. It is not a legal advice product, production security system, or compliance certification.

## Local-Only Default

Run the backend on `127.0.0.1`, keep Ollama local, and store the SQLite database and documents on trusted local hardware. No external model API is required by default.

## Application Boundary

The API does not expose raw SQL endpoints, a SQL console, shell execution, arbitrary Python execution, or privileged developer tools. Database operations are handled through application code and parameterized queries.

## User Responsibilities

Users are responsible for encryption, access control, host security, backups, deletion, retention policies, audit logging, and privacy review. SQLite is unencrypted by default.

## Public Exposure Risk

Do not expose the backend, frontend, Ollama service, database, or uploaded documents to the public internet without a security review. Public exposure can create confidentiality, privilege, privacy, unauthorized access, and model abuse risks.

## Confidential Documents

Do not run the system with privileged, confidential, regulated, or client-identifying documents until reviewed for professional responsibility, security, privacy, firm policy, and jurisdiction-specific requirements.
