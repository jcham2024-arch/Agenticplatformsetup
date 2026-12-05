"""_import.py — the one file-path module loader for tools/ (spec 01).

The framework has no package layout: tools import siblings and core modules
by file path. Every consumer repeated the same loader block; this is the one
copy (2026-12-05 hardening pass). Safe to plain-import from any module under
tools/: every real invocation path (direct run, a spec-load chain that starts
at a tools/ script, unittest discover -s .agent/tools) has tools/ on sys.path.

sys.modules is filled before exec because @dataclass resolves __module__ at
class-creation time.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType


def load_module(name: str, path: Path | str) -> ModuleType:
    """Import ``path`` as module ``name``; registered in sys.modules."""
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module
