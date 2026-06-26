import pytest

from src.document_processor import chunk_text, clean_text


def test_clean_text_collapses_whitespace():
    assert clean_text("Alpha\n\n   Beta\tGamma") == "Alpha Beta Gamma"


def test_chunk_text_uses_overlap():
    text = " ".join(f"term{i}" for i in range(120))
    chunks = chunk_text(text, chunk_size=120, overlap=20)
    assert len(chunks) > 1
    assert all(chunk.strip() for chunk in chunks)


def test_chunk_text_rejects_bad_overlap():
    with pytest.raises(ValueError):
        chunk_text("content", chunk_size=100, overlap=100)
