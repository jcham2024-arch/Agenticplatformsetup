"""canonical_json.py — the ONE serializer both runtimes share (ADR-0004).

Canonical form: sorted keys recursively, no whitespace (separators ',' ':'),
UTF-8, no BOM, LF line endings, exactly one trailing newline per JSONL line, no
wall-clock timestamps. TS mirror: src/shared/canonical.ts. Both sides MUST
serialize through this before hashing or diffing.

AUTHORED P6.1 (2026-11-28); consumed by tools writers at P6.1+; new JSONL appends
use line().
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def dumps(value: Any) -> str:
    """Canonical JSON string: sorted keys, no whitespace."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def line(value: Any) -> str:
    """JSONL line: canonical JSON + exactly one trailing newline."""
    return dumps(value) + "\n"


def short_sha(text: str, width: int = 8) -> str:
    """First `width` hex chars of sha256(text) — the shared fingerprint helper."""
    return hashlib.sha256(text.encode()).hexdigest()[:width]
