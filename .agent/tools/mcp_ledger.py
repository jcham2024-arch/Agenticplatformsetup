"""Append-only ledger writer shared by the Python MCP CLI."""
from __future__ import annotations

import _import
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
LEDGER = HERE.parent / "ledger" / "events.jsonl"


def append(event: dict[str, Any], path: Path | str | None = None) -> dict[str, Any]:
    """Append an event with a gapless seq, id, and timestamp."""
    ledger = _import.load_module("ledger", HERE.parent / "core" / "ledger.py")
    return ledger.append_event(event, Path(path) if path else LEDGER)
