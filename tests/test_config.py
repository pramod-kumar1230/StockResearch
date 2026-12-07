from pathlib import Path

import pytest

from stockresearch.config import load_settings


def test_config_resolves_relative_runtime(project_root: Path) -> None:
    settings = load_settings(project_root)
    assert settings.runtime_dir == project_root / "runtime"
    assert settings.database_path == project_root / "runtime" / "test.duckdb"


def test_unknown_config_is_rejected(project_root: Path) -> None:
    config = project_root / "config" / "app.toml"
    config.write_text('[unexpected]\nx = 1\n', encoding="utf-8")
    with pytest.raises(ValueError):
        load_settings(project_root)


def test_database_filename_cannot_escape_runtime(project_root: Path) -> None:
    config = project_root / "config" / "app.toml"
    config.write_text('[database]\nfilename = "../other.duckdb"\n', encoding="utf-8")
    with pytest.raises(ValueError):
        _ = load_settings(project_root).database_path
