"""Import shim so tools/hydrator.py runs both as a package member and directly.
Mirrors prompts/constraints.py (single source of truth there; this shim exists
only because tools/ and prompts/ are siblings, not a package)."""
from __future__ import annotations

from enum import Enum
from pathlib import Path
import importlib.util


def _load():
    src = Path(__file__).resolve().parents[1] / "prompts" / "constraints.py"
    spec = importlib.util.spec_from_file_location("constraints", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


_mod = _load()
ConstraintKey = _mod.ConstraintKey
assert_all = _mod.assert_all
