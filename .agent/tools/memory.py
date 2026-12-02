"""Read-only tiered memory query for MCP (APS-FEATURES-001 Phase 1).

Only files under .agent/memory are visible. Query text is matched
case-insensitively; an empty query lists the whole tier.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

TIERS = ("working", "episodic", "semantic")
MEMORY_ROOT = Path(__file__).resolve().parents[1] / "memory"


def query(tier: str, text: str = "") -> list[dict[str, Any]]:
    """Return matching memory entries from one tier."""
    if tier not in TIERS:
        raise ValueError(f"unknown memory tier: {tier}")
    root = MEMORY_ROOT / tier
    if not root.is_dir():
        return []
    needle = text.casefold()
    entries: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        content = path.read_text(encoding="utf-8", errors="replace")
        if needle and needle not in content.casefold():
            continue
        entries.append({
            "tier": tier,
            "path": path.relative_to(MEMORY_ROOT).as_posix(),
            "content": content,
        })
    return entries
