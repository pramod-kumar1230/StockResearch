from pathlib import Path

import pytest


@pytest.fixture
def project_root(tmp_path: Path) -> Path:
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "app.toml").write_text(
        '[app]\nenvironment = "TEST"\n[paths]\nruntime_dir = "runtime"\n'
        '[database]\nfilename = "test.duckdb"\n', encoding="utf-8"
    )
    return tmp_path
