from pathlib import Path

import duckdb
import pytest

from stockresearch.database import current_schema_version, initialize_database


def test_bootstrap_is_idempotent(tmp_path: Path) -> None:
    db = tmp_path / "nested" / "test.duckdb"
    assert initialize_database(db) == (True, 1)
    assert initialize_database(db) == (False, 1)
    assert current_schema_version(db) == 1
    con = duckdb.connect(str(db), read_only=True)
    try:
        assert con.execute("SELECT COUNT(*) FROM schema_migrations").fetchone()[0] == 1
    finally:
        con.close()


def test_rejects_newer_schema(tmp_path: Path) -> None:
    db = tmp_path / "newer.duckdb"
    initialize_database(db)
    con = duckdb.connect(str(db))
    con.execute("INSERT INTO schema_migrations (version, description) VALUES (99, 'future')")
    con.close()
    with pytest.raises(RuntimeError, match="newer"):
        initialize_database(db)
