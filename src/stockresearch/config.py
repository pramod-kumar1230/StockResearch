"""Strict application configuration and path resolution."""
from __future__ import annotations

import os
import tomllib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class AppSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = "StockResearch"
    environment: str = "TEST"


class PathsSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    runtime_dir: str = "runtime"


class DatabaseSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    filename: str = "stockresearch.duckdb"


class LoggingSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    level: str = "INFO"


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid")
    app: AppSettings = Field(default_factory=AppSettings)
    paths: PathsSettings = Field(default_factory=PathsSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    logging: LoggingSettings = Field(default_factory=LoggingSettings)
    project_root: Path = Field(exclude=True)

    @property
    def runtime_dir(self) -> Path:
        candidate = Path(os.getenv("STOCKRESEARCH_RUNTIME_DIR", self.paths.runtime_dir)).expanduser()
        return candidate if candidate.is_absolute() else self.project_root / candidate

    @property
    def database_path(self) -> Path:
        filename = Path(self.database.filename)
        if filename.is_absolute() or filename.name != self.database.filename:
            raise ValueError("Database filename must be a plain filename, not a path")
        return self.runtime_dir / filename


def load_settings(project_root: Path | None = None) -> Settings:
    root = (project_root or Path(__file__).resolve().parents[2]).resolve()
    config_file = root / "config" / "app.toml"
    if not config_file.is_file():
        raise FileNotFoundError(f"Missing configuration: {config_file}")
    with config_file.open("rb") as stream:
        payload = tomllib.load(stream)
    return Settings.model_validate({**payload, "project_root": root})
