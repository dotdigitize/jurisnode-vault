# Privacy

SPDX-License-Identifier: Apache-2.0

JurisNode Vault is designed for local processing by default.

## No Cloud API Required

No cloud API is required. No OpenAI, Anthropic, Google, or external model API is used by default. The project does not require hosted API keys.

## Local Models

Ollama runs locally and is expected at `http://localhost:11434` unless configured otherwise. Local model privacy depends on keeping Ollama on trusted local hardware and not proxying requests through untrusted services.

## Local Storage

SQLite stores local application data. Users control where documents and the database are stored through local filesystem paths and configuration.

## User Responsibilities

Users are responsible for backups, encryption, access control, deletion, retention rules, endpoint security, filesystem permissions, device security, and any required privacy review before using real documents.

## Modifications

If users modify the project to call outside services, hosted model APIs, remote databases, telemetry platforms, cloud storage, or third-party processors, the default local privacy assumptions no longer apply. Those modifications require separate security, privacy, vendor, and professional responsibility review.
