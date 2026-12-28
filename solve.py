#!/usr/bin/env python3
"""Benchmark ingestion utility.

This module provides a single public function :func:`ingest_benchmark` that
reads a JSON file containing an array of benchmark objects, validates the
payload, deduplicates entries by benchmark name keeping the most recent
timestamp, and returns a mapping of benchmark names to their latest scores.

The implementation is intentionally defensive: it checks for required
fields, correct data types, and sane values.  Errors are reported via
``ValueError`` with a clear message so that callers (including the test
suite) can assert on failure conditions.

The module also exposes a small CLI that prints the resulting mapping as
pretty‑printed JSON, making it convenient to run manually or as part of a
GitHub Action.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Mapping

__all__ = ["ingest_benchmark", "main"]

# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _parse_timestamp(ts: str) -> datetime:
    """Parse an ISO‑8601 timestamp.

    The function accepts the subset of ISO‑8601 that the benchmark data uses
    (e.g. ``2024-12-31T23:59:59Z``).  It raises ``ValueError`` if the string
    cannot be parsed.
    """
    try:
        # ``datetime.fromisoformat`` does not support the trailing ``Z``.
        if ts.endswith("Z"):
            ts = ts[:-1] + "+00:00"
        return datetime.fromisoformat(ts)
    except Exception as exc:  # pragma: no cover - defensive
        raise ValueError(f"Invalid timestamp '{ts}': {exc}") from exc

# ---------------------------------------------------------------------------
# Core ingestion logic
# ---------------------------------------------------------------------------

def ingest_benchmark(file_path: str | Path) -> Mapping[str, float]:
    """Ingest benchmark data from *file_path*.

    Parameters
    ----------
    file_path:
        Path to a JSON file containing an array of benchmark objects.

    Returns
    -------
    Mapping[str, float]
        A mapping from benchmark name to the latest score.

    Raises
    ------
    ValueError
        If the file cannot be read, the JSON is malformed, or any entry is
        missing required fields or contains invalid data.
    """
    path = Path(file_path)
    if not path.is_file():
        raise ValueError(f"File not found: {path}")

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:  # pragma: no cover - defensive
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc

    if not isinstance(raw, list):
        raise ValueError("Benchmark file must contain a JSON array")

    # Temporary storage for deduplication
    latest: Dict[str, tuple[datetime, float]] = {}

    for idx, entry in enumerate(raw, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"Entry #{idx} is not an object")

        # Required fields
        try:
            name = entry["name"]
            score = entry["score"]
            ts_raw = entry["timestamp"]
        except KeyError as exc:  # pragma: no cover - defensive
            raise ValueError(f"Entry #{idx} missing required field: {exc}") from exc

        # Validate types
        if not isinstance(name, str) or not name:
            raise ValueError(f"Entry #{idx} has invalid 'name': {name!r}")
        if not isinstance(score, (int, float)):
            raise ValueError(f"Entry #{idx} has non‑numeric 'score': {score!r}")
        if not isinstance(ts_raw, str):
            raise ValueError(f"Entry #{idx} has non‑string 'timestamp': {ts_raw!r}")

        ts = _parse_timestamp(ts_raw)

        # Deduplicate: keep the most recent timestamp
        current = latest.get(name)
        if current is None or ts > current[0]:
            latest[name] = (ts, float(score))

    # Build final mapping
    result: Dict[str, float] = {name: score for name, (_, score) in latest.items()}
    return result

# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main(argv: List[str] | None = None) -> None:
    """Command‑line interface.

    Usage::

        python -m solve <path-to-benchmarks.json>
    """
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1:
        print("Usage: python -m solve <path-to-benchmarks.json>", file=sys.stderr)
        sys.exit(1)
    path = argv[0]
    try:
        mapping = ingest_benchmark(path)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(mapping, indent=2, sort_keys=True))


if __name__ == "__main__":  # pragma: no cover - CLI
    main()
