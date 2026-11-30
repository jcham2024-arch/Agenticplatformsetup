#!/usr/bin/env python3
"""bootstrap.py — drop-in entry for the .agent/ seed (spec 15, Flaw 1 fix).

Run from any workspace containing a stamped .agent/:

    python3 .agent/bootstrap.py

Validates the seed (CONTEXT.md <-> tree), builds the wiki, prints readiness.
Python 3.11+ stdlib only; offline; exit 0 = workspace ready, exit 1 = validation
failure with the report (no silent fallback — constitution rule 3).

FIXED 2026-11-28 (first Termux run): .json files (pretty-printed) were parsed
per-line like JSONL and failed at line 1 — .json parses whole, .jsonl per line.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

AGENT = Path(__file__).resolve().parent
ROOT = AGENT.parent
VERSION_FILE = AGENT / "VERSION"
CONTEXT = ROOT / "CONTEXT.md"


def _version() -> str:
    return VERSION_FILE.read_text(encoding="utf-8").strip() if VERSION_FILE.is_file() else "unknown"


def _indexed_paths(context_text: str) -> set[str]:
    """Extract .agent/... paths referenced in CONTEXT.md (index authority)."""
    paths = set(re.findall(r"\.agent/[A-Za-z0-9_\-./]+", context_text))
    return {p.rstrip(".") for p in paths}


def _validate_seed() -> tuple[list[str], list[str]]:
    """Check the always-loaded contract files + CONTEXT.md <-> tree both ways."""
    errors: list[str] = []
    notes: list[str] = []

    required = [
        AGENT / "core" / "agent.md",
        AGENT / "core" / "constitution.md",
        AGENT / "core" / "protocol.md",
        AGENT / "registry" / "agents.json",
        AGENT / "logs" / "diff-log.jsonl",
        AGENT / "ledger" / "events.jsonl",
        AGENT / "memory" / "episodic" / "index.json",
    ]
    for p in required:
        if not p.is_file():
            errors.append(f"missing required seed file: {p.relative_to(ROOT)}")

    # .json files parse whole (pretty-printed); .jsonl parses per line.
    for json_name in ("registry/agents.json", "registry/models.json",
                      "config/routing.json"):
        p = AGENT / json_name
        if not p.is_file():
            continue
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(obj, dict) and "schema_version" not in obj:
                errors.append(f"{json_name}: missing schema_version")
        except json.JSONDecodeError as exc:
            errors.append(f"{json_name}: JSON parse error: {exc}")

    ledger = AGENT / "ledger" / "events.jsonl"
    if ledger.is_file():
        for line_no, line in enumerate(ledger.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict) and "schema_version" not in obj:
                    errors.append(f"ledger/events.jsonl:{line_no}: missing schema_version")
            except json.JSONDecodeError as exc:
                errors.append(f"ledger/events.jsonl:{line_no}: JSON parse error: {exc}")

    if CONTEXT.is_file():
        text = CONTEXT.read_text(encoding="utf-8")
        referenced = {p for p in _indexed_paths(text)
                      if (ROOT / p).is_file() and "/" in p[len(".agent/"):]}
        on_disk = {str(p.relative_to(ROOT)) for p in AGENT.rglob("*")
                   if p.is_file() and not p.name.startswith(".")
                   and "logs/sessions" not in str(p) and "logs/builds" not in str(p)}
        unindexed = sorted(on_disk - referenced)
        if unindexed:
            notes.append(f"{len(unindexed)} file(s) on disk not fully referenced in CONTEXT.md "
                         f"(rule 10 check — §B lists per-area, not full paths; informational)")
    else:
        errors.append("CONTEXT.md missing at workspace root")

    return errors, notes


def main() -> int:
    print(f"bootstrap: .agent/ seed v{_version()}")
    errors, notes = _validate_seed()
    for e in errors:
        print(f"ERROR: {e}")
    for n in notes:
        print(f"NOTE:  {n}")
    if errors:
        print("bootstrap FAILED — fix the seed; nothing was built.")
        return 1

    wiki = AGENT / "tools" / "build_wiki.py"
    if wiki.is_file():
        # Late import is intentional: build_wiki resolves ROOT from its own
        # __file__, so it must load from tools/ after sys.path is extended.
        sys.path.insert(0, str(wiki.parent))
        try:
            import build_wiki
            rc = build_wiki.main()
            if rc != 0:
                return rc
        except Exception as exc:
            # Broad catch on purpose: a third-party wiki failure must be
            # reported and still exit non-zero, never crash the seed report.
            print(f"ERROR: wiki build failed: {type(exc).__name__}: {exc}")
            return 1
    else:
        print("NOTE:  tools/build_wiki.py not present; skipping wiki build")

    print("Workspace ready. Read .agent/core/agent.md, then your profile in "
          ".agent/profiles/ (conceptualizer, taskmaster, integrator).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
