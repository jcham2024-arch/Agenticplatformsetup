"""hook_bridge.py — connect the hook registry to the tool executor.

The registry (hooks.py) decides; this module fires it and journals the
outcome. A deny blocks the call, an ask requires approval, and a hook that
fails is non-blocking but recorded — never silent (constitution rule 3).

The permission preset is the enforced boundary; hooks are an optional layer on
top for per-tool policy.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from typing import Any

_spec = importlib.util.spec_from_file_location(
    "hooks", Path(__file__).resolve().parent / "hooks.py")
_h = importlib.util.module_from_spec(_spec)
sys.modules["hooks"] = _h  # required before exec: dataclasses resolve __module__
_spec.loader.exec_module(_h)  # type: ignore[union-attr]

_lspec = importlib.util.spec_from_file_location(
    "ledger", Path(__file__).resolve().parent / "ledger.py")
_l = importlib.util.module_from_spec(_lspec)
sys.modules["ledger"] = _l
_lspec.loader.exec_module(_l)  # type: ignore[union-attr]


def fire(event: str, tool: str, args: dict, run_id: str, ledger_path: Path) -> dict[str, Any]:
    """Fire the hook registry for ``event``; journal failures.

    Returns the registry's decision, reasons, rewritten input, and failures.
    """
    try:
        registry = _h.HookRegistry()
    except Exception as exc:  # never raise into the tool path
        return {"decision": "allow", "reasons": [], "updatedInput": None,
                "failures": [f"hook registry unavailable: {exc}"]}
    out = registry.fire(event, {"tool": tool, "args": args, "run_id": run_id})
    if out.get("failures"):
        _l.append_event({"schema_version": 1, "run_id": run_id,
                         "type": "hook_failed",
                         "payload": {"event": event, "tool": tool,
                                     "failures": out["failures"]}}, ledger_path)
    return out
