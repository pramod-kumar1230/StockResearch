"""Versioned DuckDB bootstrap. No destructive migration is permitted."""

from __future__ import annotations

from pathlib import Path

import duckdb

SCHEMA_VERSION = 1


def initialize_database(path: Path) -> tuple[bool, int]:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(path))
    try:
        conn.execute("BEGIN TRANSACTION")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version INTEGER PRIMARY KEY,
                description VARCHAR NOT NULL,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        versions = {
            int(row[0]) for row in conn.execute("SELECT version FROM schema_migrations").fetchall()
        }
        if any(v > SCHEMA_VERSION for v in versions):
            raise RuntimeError("Database schema is newer than this application")
        created = False
        if 1 not in versions:
            conn.execute(
                "INSERT INTO schema_migrations (version, description) VALUES (1, ?)",
                ["Initial schema and migration tracking"],
            )
            created = True
        conn.execute("COMMIT")
        return created, SCHEMA_VERSION
    except Exception:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()


def current_schema_version(path: Path) -> int | None:
    if not path.is_file():
        return None

    conn = duckdb.connect(str(path), read_only=True)

    try:
        result = conn.execute("SELECT MAX(version) FROM schema_migrations").fetchone()

        if result is None or result[0] is None:
            return None

        return int(result[0])

    finally:
        conn.close()
