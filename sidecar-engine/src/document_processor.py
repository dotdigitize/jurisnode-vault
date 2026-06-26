import re
from pathlib import Path


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def load_text_file(path: Path) -> str:
    return clean_text(Path(path).read_text(encoding="utf-8"))


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 150) -> list[str]:
    clean = clean_text(text)
    if not clean:
        return []
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be greater than or equal to zero and less than chunk_size")

    chunks: list[str] = []
    start = 0
    while start < len(clean):
        end = min(start + chunk_size, len(clean))
        window = clean[start:end]
        if end < len(clean):
            split_at = max(window.rfind(". "), window.rfind("; "), window.rfind("\n"))
            if split_at > chunk_size * 0.45:
                end = start + split_at + 1
                window = clean[start:end]
        chunks.append(window.strip())
        if end >= len(clean):
            break
        start = max(0, end - overlap)
    return [chunk for chunk in chunks if chunk]
