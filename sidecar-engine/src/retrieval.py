import json
import math
import re
from dataclasses import dataclass
from typing import Any


TOKEN_RE = re.compile(r"[a-zA-Z0-9_'-]+")


@dataclass
class RetrievedChunk:
    document_id: int
    filename: str
    chunk_index: int
    content: str
    score: float


def tokenize(text: str) -> list[str]:
    return [match.group(0).lower() for match in TOKEN_RE.finditer(text)]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


def keyword_score(query_terms: set[str], content: str) -> float:
    if not query_terms:
        return 0.0
    tokens = tokenize(content)
    if not tokens:
        return 0.0
    token_counts = {term: tokens.count(term) for term in query_terms}
    hits = sum(token_counts.values())
    coverage = sum(1 for term in query_terms if token_counts.get(term, 0) > 0) / len(query_terms)
    return hits / max(len(tokens), 1) + coverage


def hybrid_rank(
    query: str, rows: list[dict[str, Any]], query_embedding: list[float] | None = None, limit: int = 5
) -> list[RetrievedChunk]:
    query_terms = set(tokenize(query))
    ranked: list[RetrievedChunk] = []
    for row in rows:
        keyword = keyword_score(query_terms, str(row["content"]))
        vector = 0.0
        if query_embedding and row.get("embedding_json"):
            try:
                vector = cosine_similarity(query_embedding, json.loads(row["embedding_json"]))
            except (TypeError, ValueError, json.JSONDecodeError):
                vector = 0.0
        score = keyword + max(vector, 0.0)
        if score > 0:
            ranked.append(
                RetrievedChunk(
                    document_id=int(row["document_id"]),
                    filename=str(row["filename"]),
                    chunk_index=int(row["chunk_index"]),
                    content=str(row["content"]),
                    score=round(score, 4),
                )
            )
    ranked.sort(key=lambda item: item.score, reverse=True)
    return ranked[:limit]
