"""Append-only ledger writer shared by the Python MCP CLI."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
LEDGER = HERE.parent / "ledger" / "events.jsonl"


def append(event: dict[str, Any], path: Path | str | None = None) -> dict[str, Any]:
    """Append an event with a gapless seq, id, and timestamp."""
    spec = importlib.util.spec_from_file_location(
        "ledger", HERE.parent / "core" / "ledger.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["ledger"] = module
    spec.loader.exec_module(module)
    return module.append_event(event, Path(path) if path else LEDGER)
