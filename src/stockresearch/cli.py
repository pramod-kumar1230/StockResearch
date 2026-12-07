"""M1 command-line entry point."""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence

from stockresearch import __version__
from stockresearch.config import load_settings
from stockresearch.database import current_schema_version, initialize_database
from stockresearch.logging_setup import configure_logging
from stockresearch.manifest import new_manifest, save_manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="stockresearch", description="StockResearch M1")
    parser.add_argument("--version", action="version", version=f"stockresearch {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Check config and local environment without changing the database")
    db = sub.add_parser("db", help="Database operations")
    db_sub = db.add_subparsers(dest="db_command", required=True)
    db_sub.add_parser("init", help="Initialize database schema idempotently")
    db_sub.add_parser("status", help="Display current schema version")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        settings = load_settings()
        # Validate paths before writing any files.
        db_path = settings.database_path
        if args.command == "doctor":
            print(json.dumps({
                "status": "ok", "version": __version__,
                "environment": settings.app.environment,
                "runtime_dir": str(settings.runtime_dir),
                "database_path": str(db_path),
                "database_exists": db_path.exists(),
            }, indent=2))
            return 0
        manifest = new_manifest(settings.project_root, "db " + args.db_command,
                                settings.app.environment)
        logger = configure_logging(settings.runtime_dir / "logs" / "stockresearch.jsonl",
                                   settings.logging.level)
        try:
            if args.db_command == "init":
                created, version = initialize_database(db_path)
                result = {"status": "ok", "created": created, "schema_version": version,
                          "database_path": str(db_path)}
            else:
                result = {"status": "ok", "schema_version": current_schema_version(db_path),
                          "database_path": str(db_path)}
            manifest["status"] = "success"
            logger.info("database command completed", extra={"run_id": manifest["run_id"]})
            print(json.dumps(result, indent=2))
            return 0
        except Exception as exc:
            manifest["status"] = "failed"
            manifest["error_type"] = type(exc).__name__
            logger.error("database command failed", extra={"run_id": manifest["run_id"]})
            raise
        finally:
            save_manifest(manifest, settings.runtime_dir)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
