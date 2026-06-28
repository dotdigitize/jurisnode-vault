from backend import document_store


def test_ingest_and_search_document(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(document_store.settings, "database_path", tmp_path / "vault.db")
    result = document_store.ingest_document(
        "Contract notes",
        "The supplier missed delivery milestones and the buyer recorded cure notices.",
        "case-alpha",
    )

    assert result["chunks"] == 1
    documents = document_store.list_documents("case-alpha")
    assert documents[0]["title"] == "Contract notes"

    matches = document_store.search_chunks("delivery cure notice", "case-alpha")
    assert matches
    assert matches[0]["document_title"] == "Contract notes"


def test_chat_history_round_trip(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(document_store.settings, "database_path", tmp_path / "vault.db")
    document_store.save_chat_history(
        "case-history",
        "What happened?",
        "A dummy answer.",
        [{"document_title": "Notes", "score": 0.5}],
    )

    history = document_store.get_history("case-history")
    assert history[0]["question"] == "What happened?"
    assert history[0]["retrieval_log"][0]["score"] == 0.5

