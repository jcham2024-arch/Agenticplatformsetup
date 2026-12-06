"""Import shim so tools/hydrator.py runs both as a package member and directly.

Mirrors prompts/constraints.py (single source of truth there; this shim exists
only because tools/ and prompts/ are siblings, not a package). The loader is
the shared tools/_import.py one (audit 2, finding 5: the tenth copy is gone).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _import  # noqa: E402

_mod = _import.load_module(
    "constraints", Path(__file__).resolve().parents[1] / "prompts" / "constraints.py")
ConstraintKey = _mod.ConstraintKey
assert_all = _mod.assert_all
