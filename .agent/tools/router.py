"""Cascade router — rules -> keyword classifier -> FUZZY fallback (spec 10, 15).

Python 3.11+ stdlib only. Deterministic; the LLM never routes (invariant 3).
Emits a typed RouteDecision; FUZZY falls back only when confidence < 0.6 and logs
`router_ambiguous` to the ledger.

AUTHORED P4' (2026-11-27); RUN + 50-fixture gate when shell/CI exists
(verification.md: gates 11 of PLAN-2 §6). Do not claim passing until then.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import pathlib
from typing import Any

CONFIDENCE_FLOOR = 0.6

# Tier-1 rules: exact match, confidence 1.0 (evaluated in file order, first wins).
RULES = [
    ("known-skill", "skill"),
    ("named-anchor", "STAIR"),
    ("section-heading", "STAIR"),
    ("relational", "GRAPH"),
]

# Tier-2 classifier keywords (weighted; deterministic scoring, NOT an LLM).
KEYWORDS: dict[str, float] = {
    "spec": 0.4, "constitution": 0.4, "profile": 0.3, "route": 0.3,
    "ledger": 0.3, "diff-log": 0.3, "memory": 0.2, "how": 0.2,
    "where": 0.2, "what": 0.1, "why": 0.1, "relate": 0.2,
    "between": 0.2, "compare": 0.2,
}


@dataclass
class RouteDecision:
    """Typed decision — invariant 3: no routing without one."""

    query: str
    tier: str          # rule | classifier | fuzzy
    rule_id: str | None
    route: str         # DIRECT | STAIR | GRAPH | FUZZY
    confidence: float
    tokens: int
    ambiguous: bool = False
    meta: dict[str, Any] = field(default_factory=dict)

    def to_payload(self) -> dict[str, Any]:
        return {
            "tier": self.tier, "rule_id": self.rule_id, "route": self.route,
            "confidence": round(self.confidence, 3), "tokens": self.tokens,
            "ambiguous": self.ambiguous, "meta": self.meta,
        }


def _load_rules(path: pathlib.Path | None = None) -> list[dict[str, Any]]:
    """Load config/routing.json (composition root); missing file = error."""
    p = path or pathlib.Path(__file__).resolve().parents[1] / "config" / "routing.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    if data.get("schema_version", 0) < 1:
        raise ValueError(f"{p}: schema_version missing/too old")
    return data["routes"]


def _rule_match(query: str) -> tuple[str, str] | None:
    """Tier 1: exact deterministic match (confidence 1.0)."""
    q = query.lower()
    if q.startswith("/") or q.endswith(".md") or ".json" in q:
        return ("named-anchor", "STAIR")
    if q.startswith("#") or "heading:" in q:
        return ("section-heading", "STAIR")
    if q.startswith("skill:") or q.startswith("skill "):
        return ("known-skill", "DIRECT")
    words = q.split()
    if len(words) >= 2 and any(w in ("vs", "between", "relate", "compare") for w in words):
        return ("relational", "GRAPH")
    return None


def _classifier_score(query: str) -> float:
    """Tier 2: keyword-weighted score in [0, 1); deterministic."""
    q = query.lower()
    score = sum(w for k, w in KEYWORDS.items() if k in q)
    return min(score / 1.5, 0.95)  # saturate below 1.0; never claims certainty


def _fuzzy_match(query: str, entries: list[str]) -> str | None:
    """Tier 3: substring match on basename + heading tokens (spec 10)."""
    q_tokens = set(query.lower().split())
    best, best_hits = None, 0
    for entry in entries:
        e_tokens = set(entry.lower().replace("/", " ").replace("-", " ").split())
        hits = len(q_tokens & e_tokens)
        if hits > best_hits:
            best, best_hits = entry, hits
    return best


def route(query: str, entries: list[str] | None = None) -> RouteDecision:
    """Cascade: rules (1.0) -> classifier (score) -> FUZZY (< 0.6)."""
    rules = _load_rules()
    budget = {r["route"]: r["tokens"] for r in rules}

    hit = _rule_match(query)
    if hit:
        rule_id, rt = hit
        return RouteDecision(query, "rule", rule_id, rt, 1.0, budget.get(rt, 200))

    conf = _classifier_score(query)
    if conf >= CONFIDENCE_FLOOR:
        return RouteDecision(query, "classifier", None, "STAIR", conf, budget.get("STAIR", 400))

    fuzzy_target = _fuzzy_match(query, entries or [])
    return RouteDecision(query, "fuzzy", None, "FUZZY", conf, budget.get("FUZZY", 200),
                         ambiguous=True,
                         meta={"target": fuzzy_target, "event": "router_ambiguous",
                               "threshold": CONFIDENCE_FLOOR})


if __name__ == "__main__":  # manual smoke, not a gate
    import sys
    print(json.dumps(route(sys.argv[1]).to_payload(), indent=2))
