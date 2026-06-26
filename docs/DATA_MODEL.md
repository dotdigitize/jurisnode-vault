# Data Model

## cases

Stores local case workspaces with `id`, `case_name`, and `created_at`.

## documents

Stores ingested text with `case_id`, `filename`, `title`, raw cleaned `text`, `character_count`, and `created_at`.

## chunks

Stores retrieval units with `document_id`, `case_id`, `chunk_index`, `content`, optional `embedding_json`, and `created_at`.

## case_history

Stores user and assistant messages with optional serialized trajectory data.

The API uses parameterized queries through `aiosqlite` and does not expose raw SQL endpoints.
