# Spec 15 — Python stdlib runtime (P6-alt) and loop detection

Fixes WA-APS-001 Flaw 1 (P6 shell dependency) and Flaw 2 (wiki gate on P6), adds
Addition 1 (cascade router) and Addition 2 (loop detection). Everything here is
Python 3.11+ **stdlib only** — zero pip, zero network — and runs under the current
harness. The TypeScript runtime (spec 09) becomes a byte-identical migration, not a
prerequisite. Same JSON schemas as specs 10/13; same output on fixtures.

## Components

| File | Role | Source addition |
|---|---|---|
| `bootstrap.py` | drop-in entry: install-check, seed validation (CONTEXT.md ↔ tree), wiki build, readiness print | Flaw 1 |
| `tools/router.py` | cascade router: rules (conf 1.0) → keyword classifier (weighted score) → FUZZY (< 0.6); emits typed `RouteDecision`; logs `router_ambiguous` | Addition 1 |
| `tools/hydrator.py` | deterministic context assembly: prefix + files + sidecars + working memory + episodic-if-requested; 0 tokens | Addition 1 |
| `tools/rebuild.py` | ledger → state rebuild (spec 13) + diff-log replay (specs/03) | Addition 4 |
| `tools/loop_detector.py` | 4 signals, every turn (below) | Addition 2 |
| `tools/build_wiki.py` | manifest-driven static HTML wiki + llms.txt (spec 11); stdlib template | Flaw 2 |
| `tools/sidecars.py` | sidecar sync + `--check` (spec 11) | invariant 8 |
| `tools/verify.py` | full acceptance script (PLAN-2 §6 items 1–15) | Flaw 5 |

## Cascade router (refines spec 10)

Tier 1 rules — exact match on known-skill / named-anchor / section-heading /
relational; confidence 1.0. Tier 2 classifier — a keyword-weighted scoring function
in `router.py` (NOT an LLM; deterministic); confidence = weighted score. Tier 3
FUZZY — only when confidence < 0.6 (default); last-resort rule + `router_ambiguous`
ledger event carrying the query and chosen fallback. The LLM never routes
(invariant 3; research: deterministic + cheap classifier covers ~95%).

## Loop detector (runs every turn; integrator owns the response)

| Signal | Trigger | Result |
|---|---|---|
| state stagnation | same tree sha + same status for N ≥ 3 turns | warning |
| failure persistence | same failure signature N ≥ 2 turns | warning |
| action repetition | same tool + same args × 3 in a 6-turn window | warning |
| intent-action gap | strong metacognitive phrase ("wait", "let me try differently", "this is getting complex", "I think I see the issue", "let me simplify") followed by the same action; weak fillers ("hmm", "but", "however") don't count | warning; 2 in a row → halt |

`warning` → integrator logs to the ledger. `halt` → session stops, human notified
(invariant 7). Detector state lives in the session log; it is deterministic and
testable.

## Hard invariants implemented here (PLAN-2 §4)

- verifier enforces no-suppression (invariant 1): greps for `# noqa`,
  `# type: ignore`, skipped checks, threshold lowering — any hit fails.
- executor allowlist (EP-8 reference impl): explicit tool allowlist, no shell
  escape, real exit codes (invariant 2).
- hydrator rejects requests without a typed `RouteDecision` (invariant 3).

## Fixtures and gates (authored P5′/P6-alt, executed when shell/CI available)

1. Routing: 50 queries in `tests/fixtures/routing/` — rules ≥60%, classifier ≥30%
   of remainder, FUZZY <10%; every FUZZY logged.
2. Loop: 10 fixture sessions in `tests/fixtures/loops/` — 8 loops detected, 2
   legitimate iterations pass; precision ≥ 0.8.
3. Rebuild: 5 fixtures — byte-identical state from `events.jsonl`; delete
   `memory/working/` → rebuild restores it.
4. Bootstrap: clean-dir copy → `python .agent/bootstrap.py` exits 0, seed valid.
5. Wiki: `build_wiki.py --check` exits 0, byte-identical output ×2.
6. Examples: 3 worked examples in `examples/` run end-to-end via bootstrap.
7. Upgrade/downgrade fixtures (WA-COMMERCIAL §5.3): both directions lossless.

## Deferred-until-shell note

All commands above are authored in P5′/P6-alt with their gates written as
executable checks; per `.agent/contracts/verification.md`, until a shell/CI run
happens each gate is recorded as AUTHORED-NOT-RUN — never claimed passing
(constitution rule 5).
