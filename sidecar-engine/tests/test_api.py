import pytest
from fastapi.testclient import TestClient

from src import server
from src.database import Database


@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_db = Database(tmp_path / "api.sqlite3")
    monkeypatch.setattr(server, "database", test_db)

    async def fake_embed(model: str, text: str):
        raise RuntimeError("ollama disabled in tests")

    async def fake_health(required):
        return "unavailable", {name: "unknown" for name in required}, ["Ollama disabled in tests"]

    monkeypatch.setattr(server.ollama, "embed", fake_embed)
    monkeypatch.setattr(server.ollama, "health_for", fake_health)
    with TestClient(server.app) as test_client:
        yield test_client


def test_health_without_ollama(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "ok"
    assert response.json()["status"] == "degraded"


def test_case_ingest_and_query_keyword_fallback(client):
    case = client.post("/api/cases", json={"case_name": "Demo"}).json()
    ingest = client.post(
        "/api/ingest",
        json={
            "case_id": case["id"],
            "filename": "demo.txt",
            "title": "Demo",
            "text": "The contract mentions delivery on March 4. The buyer alleges late shipment.",
        },
    )
    assert ingest.status_code == 200
    assert ingest.json()["chunks_created"] == 1

    query = client.post("/api/query", json={"case_id": case["id"], "question": "What mentions delivery?"})
    assert query.status_code == 200
    payload = query.json()
    assert payload["sources"]
    assert "not legal advice" in payload["answer"].lower()
