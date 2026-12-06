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
# Result-bounded (not scan-bounded): the cap limits the returned list; with a
# rare needle a big tier is still fully scanned. Parity: src/mcp-tools.ts.
MAX_ENTRIES = 50
MAX_ENTRY_CHARS = 10_000


def query(tier: str, text: str = "") -> list[dict[str, Any]]:
    """Return matching memory entries from one tier (bounded)."""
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
        if len(entries) >= MAX_ENTRIES:
            break
        content = path.read_text(encoding="utf-8", errors="replace")
        if needle and needle not in content.casefold():
            continue
        if len(content) > MAX_ENTRY_CHARS:
            content = content[:MAX_ENTRY_CHARS] + "\u2026[truncated]"
        entries.append({
            "tier": tier,
            "path": path.relative_to(MEMORY_ROOT).as_posix(),
            "content": content,
        })
    return entries
