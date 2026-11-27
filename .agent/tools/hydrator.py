"""Deterministic context hydrator (spec 15 Addition 1) — 0 LLM tokens.

Loads: role prefix + files the RouteDecision names + sidecars + working memory
(+ episodic/semantic only when the router requested them). Assembles the envelope
(prompts/envelope/ contract) and enforces the token ceiling with truncation +
notice — never a silent drop (spec 10).

AUTHORED P4' (2026-11-27); RUN when shell/CI exists. Gates: bundle ceiling
enforced; refusal without a typed RouteDecision (invariant 3).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import pathlib
from typing import Any

try:  # prompts skeleton ships alongside tools/
    from prompts.constraints import ConstraintKey, assert_all
except ImportError:  # pragma: no cover - direct-run fallback
    from .constraints_shim import ConstraintKey, assert_all  # type: ignore

BYTES_PER_TOKEN = 4


@dataclass
class Bundle:
    route: str
    files: list[tuple[str, int]] = field(default_factory=list)  # (path, bytes)
    parts: list[str] = field(default_factory=list)
    truncated: bool = False
    notice: str | None = None

    @property
    def est_tokens(self) -> int:
        return sum(b for _, b in self.files) // BYTES_PER_TOKEN

    def envelope(self) -> str:
        """Assemble the envelope (prompts/envelope contract)."""
        head = f"[route={self.route} files={len(self.files)} est_tokens={self.est_tokens}]"
        notice = f"\n[TRUNCATED: {self.notice}]" if self.notice else ""
        return head + "\n" + "\n".join(self.parts) + notice


def hydrate(decision, workspace: pathlib.Path, *, ceiling: int = 25000,
            required_keys: set[ConstraintKey] | None = None) -> Bundle:
    """Assemble the context bundle for a typed RouteDecision.

    Refuses to run without a decision (invariant 3). Over-ceiling bundles are
    truncated at file boundaries and the overflow is reported.
    """
    if decision is None or not getattr(decision, "route", None):
        raise ValueError("hydrator requires a typed RouteDecision (invariant 3)")

    keys = required_keys or {ConstraintKey.ROUTE_DECISION, ConstraintKey.OBSERVATION_CONTRACT}
    assert_all(keys)

    bundle = Bundle(route=decision.route)
    total = 0
    for name in getattr(decision, "meta", {}).get("targets", []) or []:
        p = workspace / name
        if not p.is_file():
            continue
        size = p.stat().st_size
        if total + size > ceiling * BYTES_PER_TOKEN:
            bundle.truncated = True
            bundle.notice = f"{name} (+ rest) exceeded {ceiling} tokens"
            break
        total += size
        bundle.files.append((name, size))
        bundle.parts.append(p.read_text(encoding="utf-8"))
    return bundle
