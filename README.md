# StockResearch: Milestone M1

**Scope:** Production-quality project foundation only. No stock data acquisition, financial analysis, LLM, or trading features yet.

## Prerequisites
- macOS (or Linux/Windows) with Python 3.12+
- Git and [uv](https://docs.astral.sh/uv/) installed
- Internet access once to download dependencies

## Mac Terminal: installation

Unzip the archive, then from Terminal:

```sh
cd StockResearch_M1
uv python install 3.12
uv sync --extra dev
uv lock
```

**Important:** `uv.lock` is generated on your machine because this offline delivery environment cannot resolve and lock dependencies. Run `uv run ruff format .` before the initial commit. Commit it before opening the first PR. The CI workflow deliberately uses `uv sync --frozen` so CI fails if the lockfile is missing or stale.

## Supported commands

```sh
uv run stockresearch --help
uv run stockresearch --version
uv run stockresearch doctor
uv run stockresearch db init
uv run stockresearch db status
```

`doctor` does not modify the database. `db init` creates `runtime/stockresearch.duckdb` and is safe to run repeatedly. `db status` reports the schema version or null if not initialized.

Each database command writes a JSON run manifest to `runtime/manifests/` and a JSON log record to `runtime/logs/stockresearch.jsonl`. The runtime folder is excluded from Git.

## Verification commands (Terminal)

```sh
uv run ruff check .
uv run ruff format .
uv run ruff check .
uv run mypy src
uv run pytest -q
uv run stockresearch doctor
uv run stockresearch db init
uv run stockresearch db init
uv run stockresearch db status
```

Expected: lint, type checks, and tests pass; first `db init` returns `created: true`, second returns `created: false`; schema version is 1.

## TEST before PROD

This is a standalone application and does **not** read or write any PortfolioManager files. Its default environment label is `TEST`. You can isolate runtime data using:

```sh
STOCKRESEARCH_RUNTIME_DIR="$HOME/StockResearch_TEST" uv run stockresearch db init
```

For Git promotion use `feature/m1-foundation` -> `test` -> `main`, running the full verification suite after merging to test and before main. Do not commit `runtime/`, credentials, downloaded reports, or data files.

## Acceptance criteria
- Clean install with locked dependencies and passing CI
- CLI help/version/doctor available
- Strict config and safe paths
- Idempotent DuckDB schema initialization with version table
- Structured logs and atomic run manifests
- Unit tests and error handling
- No portfolio data touched

## M2 next
Security master (symbol/ISIN), source-document registry, file hashes and idempotent ingestion. These are intentionally excluded from M1.
