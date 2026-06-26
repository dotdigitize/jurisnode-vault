import pytest

from src.database import Database


@pytest.mark.asyncio
async def test_database_initialization_and_case(tmp_path):
    db = Database(tmp_path / "vault.sqlite3")
    await db.initialize()
    created = await db.create_case("Alpha Matter")
    assert created["id"] == 1
    assert created["case_name"] == "Alpha Matter"
    assert await db.case_exists(1)
