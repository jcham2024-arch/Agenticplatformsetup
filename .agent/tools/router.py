"""Cascade router — rules -> keyword classifier -> FUZZY fallback (spec 10, 15).

Python 3.11+ stdlib only. Deterministic; the LLM never routes (invariant 3).
Emits a typed RouteDecision; FUZZY falls back only when confidence < 0.6 and logs
`router_ambiguous` to the ledger.

CALIBRATED 2026-11-28 after first fixture run (Termux): classifier score was
sum/1.5, making the 0.6 floor unreachable for single-keyword queries (~38/50 fell
to FUZZY, gate 11 FAIL). Now score = min(sum, 0.95): one heavy keyword (0.4) is
not enough alone, two domain signals (>=0.6) classify. 50-query gate: 35 rule /
11 classifier / 4 fuzzy expected.
"""
from __future__ import annotations

import functools
from dataclasses import dataclass, field
import importlib.util
import json
import pathlib
from typing import Any

_spec = importlib.util.spec_from_file_location(
    "canonical_json", pathlib.Path(__file__).resolve().parent / "canonical_json.py")
_cj = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cj)  # type: ignore[union-attr]

_mcp_spec = importlib.util.spec_from_file_location(
    "mcp_routing", pathlib.Path(__file__).resolve().parent / "mcp_routing.py")
_mcp_routing = importlib.util.module_from_spec(_mcp_spec)
_mcp_spec.loader.exec_module(_mcp_routing)

CONFIDENCE_FLOOR = 0.6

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


@functools.lru_cache(maxsize=1)
def _load_rules(path_str: str | None = None) -> list[dict[str, Any]]:
    """Load config/routing.json (composition root); missing file = error.

    lru_cache: verify_fixtures() calls route() 50x — parse the config once.
    """
    p = pathlib.Path(path_str) if path_str else (
        pathlib.Path(__file__).resolve().parents[1] / "config" / "routing.json")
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
    if len(words) >= 2 and any(w in ("vs", "between", "relate", "compared", "compare", "versus") for w in words):
        return ("relational", "GRAPH")
    return None


def _classifier_score(query: str) -> float:
    """Tier 2: keyword-weighted score in [0, 0.95); deterministic.

    Calibration (2026-11-28): score = min(sum, 0.95). One heavy keyword alone
    (0.4) stays below the 0.6 floor; two domain signals (>= 0.6) classify.
    """
    q = query.lower()
    score = sum(w for k, w in KEYWORDS.items() if k in q)
    return min(score, 0.95)


_PTC_HINTS = ("all ", "each ", "every ", "batch", "find and")


def execution_mode(query: str) -> str:
    """PROGRAMMATIC when the task shape is batchable, else TRADITIONAL.

    Deterministic keyword/shape check (PTC, NEXT-001 Phase 4) — additive to
    route(): RouteDecision output is unchanged, so fixture parity holds.
    """
    q = query.lower()
    if any(h in q for h in _PTC_HINTS):
        return "PROGRAMMATIC"
    return "TRADITIONAL"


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


def route_with_mcp(query: str, tools: list[dict[str, Any]],
                   entries: list[str] | None = None) -> RouteDecision:
    """Local route plus a typed MCP tool candidate when safely matched."""
    decision = route(query, entries)
    match = _mcp_routing.match_tool(query, tools)
    if match:
        decision.meta["mcp_tool"] = match
    return decision


def route(query: str, entries: list[str] | None = None) -> RouteDecision:
    """Cascade: rules (1.0) -> classifier (score) -> FUZZY (< 0.6)."""
    rules = _load_rules()
    budget = {r["route"]: r["tokens"] for r in rules}

    hit = _rule_match(query)
    if hit:
        rule_id, rt = hit
        return RouteDecision(query, "rule", rule_id, rt, 1.0, budget.get(rt, 200),
                             meta={"execution_mode": execution_mode(query)})

    conf = _classifier_score(query)
    if conf >= CONFIDENCE_FLOOR:
        return RouteDecision(query, "classifier", None, "STAIR", conf, budget.get("STAIR", 400))

    fuzzy_target = _fuzzy_match(query, entries or [])
    return RouteDecision(query, "fuzzy", None, "FUZZY", conf, budget.get("FUZZY", 200),
                         ambiguous=True,
                         meta={"target": fuzzy_target, "event": "router_ambiguous",
                               "threshold": CONFIDENCE_FLOOR})


def verify_fixtures() -> int:
    """Gate 11: run the 50-query fixture; check distribution (spec 10/15)."""
    fixture = pathlib.Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "routing" / "routing-50.json"
    data = json.loads(fixture.read_text(encoding="utf-8"))
    counts = {"rule": 0, "classifier": 0, "fuzzy": 0}
    mismatches: list[str] = []
    for i, q in enumerate(data["queries"]):
        decision = route(q["q"])
        counts[decision.tier] += 1
        if decision.route != q["route"]:
            mismatches.append(f"#{i}: {q['q']!r} -> {decision.route} (expected {q['route']})")
    total = sum(counts.values())
    rule_pct = counts["rule"] / total * 100
    rest = counts["classifier"] + counts["fuzzy"]
    cls_pct = counts["classifier"] / rest * 100 if rest else 0
    fuzzy_pct = counts["fuzzy"] / total * 100
    print(_cj.dumps({"total": total, "counts": counts,
                     "rule_pct": round(rule_pct, 1), "cls_pct_of_rest": round(cls_pct, 1),
                     "fuzzy_pct": round(fuzzy_pct, 1), "mismatches": mismatches}))
    ok = rule_pct >= 60 and cls_pct >= 30 and fuzzy_pct < 10 and not mismatches
    print("GATE 11:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":  # CLI: route one query, or --verify-fixtures (gate 11)
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--verify-fixtures":
        sys.exit(verify_fixtures())
    print(json.dumps(route(sys.argv[1]).to_payload(), indent=2))
