"""sidecars.py — sidecar sync + --check (spec 11; invariant 8).

Convention: every src/**/*.ts over ~40 lines has an adjacent same-name .md sidecar
holding purpose/rationale/invariants; a code change and its sidecar update land in
the same change set. CI runs `--check`; drift fails the build.

AUTHORED P5' (2026-11-27); RUN when shell/CI exists (verification.md).
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def scan(src_dir: pathlib.Path) -> tuple[list[str], list[str]]:
    """Return (violations, checked) for the sidecar convention."""
    violations: list[str] = []
    checked: list[str] = []
    for ts in sorted(src_dir.rglob("*.ts")):
        rel = ts.relative_to(ROOT)
        if any(part in ("node_modules", "dist", ".git") for part in rel.parts):
            continue
        checked.append(str(rel))
        lines = ts.read_text(encoding="utf-8").count("\n") + 1
        if lines > 40:
            sidecar = ts.with_suffix(".md")
            if not sidecar.is_file():
                violations.append(f"{rel}: {lines} lines but no sidecar {sidecar.name}")
    return violations, checked


def check() -> int:
    src = ROOT / "src"  # TS runtime landed P6 (2026-11-29); scan the repo src/
    if not src.is_dir():
        print("--check ok: no src/ yet (TS runtime is P6; convention armed)")
        return 0
    violations, checked = scan(src)
    print(json.dumps({"checked": len(checked), "violations": violations}, indent=2))
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(check())
