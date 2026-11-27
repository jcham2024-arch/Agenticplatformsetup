# HANDOFF

## State

- Workspace: AGENT (`/storage/emulated/0/AGENT`), file-tools-only session (no shell).
- Cloud home: github.com/jcham2024-arch/Agenticplatformsetup — `main` @ **21ca89e**
  (P1–P5 build `7223c9df`, repair `07ffd5b9`, v2 ingestion `eb969b5`, P3-mem
  `21ca89e`; P2′+P4′ in progress).
- Execution record: `.agent/logs/sessions/2026-11-26-p1-p5-build.md` + git history.
  (The SDD ledger was lost in a local workspace rewind; commits are the record.)
- 2026-11-27 events: sha-rotation repair; workspace rewind (remote canonical);
  WA-APS-001 + WA-COMMERCIAL-001 ingested; P3-mem executed; P2′ + P4′ executed
  (integrator + yaml pairs, prompts skeleton, cascade router + hydrator + 50-query
  fixture).

## Committed Changes (built this session)

| # | Change | Files |
|---|---|---|
| 1 | P1 core contract | `AGENTS.md`, `.agent/core/{agent,constitution,protocol}.md`, `.agent/{README.md,VERSION}` |
| 2 | P2 structure | `registry/` (2), `profiles/` (4), `contracts/` (6), `behaviors/stages/` (4), `behaviors/workflows/` (4) |
| 3 | P3 state + logs | `logs/` skeleton, `state/` (2), `runs/` (2), `benchmarks/` (2), `config/routing.json`, `FRAMEWORK.json`, `.env.example` |
| 4 | P4 factories | `workspace-factory/` (README + 18 templates), `role-factory/README.md` |
| 5 | P5 verification | `CONTEXT.md`, edit dry run, session summary, this file |
| 6 | P3-mem (v2) | `memory/` 3 tiers + 6 lessons + episodic chain, `ledger/events.jsonl` (backfilled), spec-gap + loop workflows |
| 7 | P2′ (v2) | `profiles/integrator` (.md+.yaml) + yaml pairs for the other 2 roles, `registry/agents.json` 4 entries, ownership table 3 roles, `prompts/` skeleton (graph/envelope/prefixes/constraints.py) |
| 8 | P4′ (v2) | `tools/router.py` (3-tier cascade, typed RouteDecision), `tools/hydrator.py` (+ shim), `config/routing.json` schema_version 2 (classifier tier), `tests/fixtures/routing/routing-50.json` (50 queries) |

## What Remains

| Task | Status | Notes |
|---|---|---|
| P1′ scaffolding | done | docs/extension-points.md, LICENSE, CHANGELOG, CONTRIBUTING, .gitignore, adr/0001+index, ci.yml (authored) |
| P3-mem | done | gates 1–3 met; 4–5 authored (spec 13) |
| P2′ | done | 3 roles × (.md+.yaml) + TEMPLATE; integrator registered; prompts skeleton |
| P4′ | done | router + hydrator + fixture AUTHORED-NOT-RUN (gate 11: rules ≥60%, classifier ≥30%, FUZZY <10%) |
| P5′ | pending | `tools/build_wiki.py` + `sidecars.py` + `docs/compatibility.md` + CONTEXT/HANDOFF refresh |
| P6-alt | pending | bootstrap, rebuild, loop_detector, verify, export fixtures, examples, EP conformance tests |
| P6 | pending | TypeScript migration (byte-identical to P6-alt) |
| registry/models.json tiers | open | placeholders `unassigned` until operator picks models |
| skills library | open | starts empty — settled (PLAN-2 §7) |
| 4 instruction MDs not attached | open | PROJECT-FAMILY-ARCHITECTURE searched for in WorkspaceAlpha newDocs/ 2026-11-27 — NOT FOUND (no newDocs/ in any accessible workspace); needs operator pointer. ROUTER-EXECUTOR-REVISION, DEFAULT-STATE-PUNCHLIST, APEX-VERIFICATION-HARDENING also unattached |

## Unresolved Issues

1. JSON validation by structural read only until P6 machine gate (schema_version).
2. diff-log fingerprints bytes/lines until P6-alt computes real sha256.
3. Local workspace `.agent/` tree lost to rewind; remote canonical — restore
   locally (file_history or remote sync) before in-place local framework edits.
4. routing.json `classifier` block: FUZZY budget mapping in router.py hardcodes
   budget fallbacks — single source is routing.json once hydrator consumes it
   (P4′ polish, noted for the integrator's next pass).

## Notes for Next Agent

- P6 hazard: workspace root `.git/` exists — inspect before any `git init`.
- Do: read `AGENTS.md` → `core/constitution.md` → your profile before acting.
- Do: diffs/appends only; journal everything (`logs/diff-log.jsonl`, spec 03).
- Don't: edit `core/` in a child; overrides go in marked `> @override` sections.
- Don't: run P6 steps without the node/tsc gate (constitution rule 4).
- The ledger's Ruling: lines are binding context — read them before deviating.
