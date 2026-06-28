from __future__ import annotations

from .config import settings
from .database import init_db
from .document_store import seed_from_directory


def main() -> None:
    init_db()
    results = seed_from_directory(settings.sample_documents_dir, settings.default_case_id)
    print(f"Seeded {len(results)} dummy documents into {settings.database_path}")


if __name__ == "__main__":
    main()

