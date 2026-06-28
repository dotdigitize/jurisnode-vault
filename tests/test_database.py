from pathlib import Path

from backend.database import connect, init_db


def test_init_db_creates_required_tables(tmp_path: Path) -> None:
    db_path = tmp_path / "vault.db"
    init_db(db_path)

    with connect(db_path) as connection:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()

    tables = {row["name"] for row in rows}
    assert {"cases", "documents", "chunks", "chat_history"}.issubset(tables)

