# router.md — sidecar for src/router.ts

## Purpose

TS port of `.agent/tools/router.py` (cascade router, spec 10/15). Same tier
semantics: rules (confidence 1.0, first match wins) → keyword classifier
(deterministic scoring, no LLM) → FUZZY fallback below the 0.6 floor.

## Design rationale

- Implements ADR-0003 (zero runtime deps — no Zod; plain TS types).
- Implements ADR-0004 indirectly: `distributionJson` hand-assembles the
  distribution JSON in **sorted-key order** with Python-faithful float rendering
  (`pyFloat`) because `JSON.stringify(75.0)` emits `75` while Python emits
  `75.0` — the one float-format divergence JSON.stringify cannot express.
  `canonical.ts` stays float-naive; this file owns the parity-critical case.
- Calibrated 2026-11-28 against the operator's Termux fixture run (see
  `.agent/logs/builds/2026-11-28-gates.md`): scoring `min(sum, 0.95)`, fixture
  35 rule / 11 classifier / 4 fuzzy (golden total 51 after the operator's local
  edit — the TS reads the same file, so parity holds).

## Invariants enforced

- Invariant 3: no routing without a typed `RouteDecision`.
- Deterministic: same query + entries → same decision, always.

## Edge cases

- Queries containing both relational words and domain keywords: the rule tier
  fires first (first-match-wins) — matches Python.
- Empty fixture: counts all zero → distribution gate FAILs (division guarded).
- `pyFloat`: integral results render `75.0` (one decimal) to match
  `json.dumps(round(x, 1))`.
- `runFixtures` wraps the whole run: unreadable fixture or missing `queries`
  array returns an `error:` JSON line with pass=false (CLI exit 1), never a
  raw stack.

## Related

- `tests/ts/router.test.ts` — tier + parity unit tests.
- `tests/golden/routing/distribution.json` — frozen golden (G8).
- Python twin: `.agent/tools/router.py`.
