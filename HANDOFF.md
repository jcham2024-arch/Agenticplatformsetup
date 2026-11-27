# HANDOFF

## State

- Workspace: AGENT (`/storage/emulated/0/AGENT`), file-tools-only session (no shell).
- Cloud home: github.com/jcham2024-arch/Agenticplatformsetup — `main` @ **09a752e**
  (P1–P5 build `7223c9df`, repair `07ffd5b9`, v2 ingestion `eb969b5`, P3-mem
  `21ca89e`, P2′+P4′ `09a752e`; P5′ in progress).
- Execution record: `.agent/logs/sessions/2026-11-26-p1-p5-build.md` + git history.
  (The SDD ledger was lost in a local workspace rewind; commits are the record.)
- 2026-11-27 events: sha-rotation repair; workspace rewind (remote canonical);
  WA-APS-001 + WA-COMMERCIAL-001 ingested; P3-mem, P2′, P4′ executed; P5′ executed
  (stdlib wiki builder + sidecars + compatibility matrix + docs manifest).

## Committed Changes (built this session)

| # | Change | Files |
|---|---|---|
| 1 | P1 core contract | `AGENTS.md`, `.agent/core/{agent,constitution,protocol}.md`, `.agent/{README.md,VERSION}` |
| 2 | P2 structure | `registry/` (2), `profiles/` (4), `contracts/` (6), `behaviors/stages/` (4), `behaviors/workflows/` (4) |
| 3 | P3 state + logs | `logs/` skeleton, `state/` (2), `runs/` (2), `benchmarks/` (2), `config/routing.json`, `FRAMEWORK.json`, `.env.example` |
| 4 | P4 factories | `workspace-factory/` (README + 18 templates), `role-factory/README.md` |
| 5 | P5 verification | `CONTEXT.md`, edit dry run, session summary, this file |
| 6 | P3-mem (v2) | `memory/` 3 tiers + 6 lessons + episodic chain, `ledger/events.jsonl` (backfilled), spec-gap + loop workflows |
| 7 | P2′ (v2) | `profiles/integrator` (.md+.yaml) + yaml pairs, `registry/agents.json` 4 entries, ownership table 3 roles, `prompts/` skeleton |
| 8 | P4′ (v2) | `tools/router.py`, `tools/hydrator.py` (+ shim), `config/routing.json` v2, routing fixture (50 queries) |
| 9 | P5′ (v2) | `tools/build_wiki.py` (--check determinism), `tools/sidecars.py` (--check), `.agent/prompts/docs-manifest.json` (22 pages), `docs/compatibility.md` |

## What Remains

| Task | Status | Notes |
|---|---|---|
| P1′ scaffolding | done | docs/extension-points.md, LICENSE, CHANGELOG, CONTRIBUTING, .gitignore, adr/0001+index, ci.yml (authored) |
| P3-mem | done | gates 1–3 met; 4–5 authored (spec 13) |
| P2′ | done | 3 roles × (.md+.yaml) + TEMPLATE; integrator registered; prompts skeleton |
| P4′ | done | router + hydrator + fixture AUTHORED-NOT-RUN (gate 11) |
| P5′ | done | wiki builder + sidecars + compatibility AUTHORED-NOT-RUN (`build_wiki.py --check` gate 10) |
| P6-alt | pending | bootstrap, rebuild, loop_detector, verify, export fixtures, examples, EP conformance tests |
| P6 | pending | TypeScript migration (byte-identical to P6-alt) |
| registry/models.json tiers | open | placeholders `unassigned` until operator picks models |
| skills library | open | starts empty — settled (PLAN-2 §7) |
| 4 instruction MDs not attached | open | PROJECT-FAMILY-ARCHITECTURE searched 2026-11-27 in WorkspaceAlpha newDocs/ — NOT FOUND; needs operator pointer. ROUTER-EXECUTOR-REVISION, DEFAULT-STATE-PUNCHLIST, APEX-VERIFICATION-HARDENING also unattached |

## Unresolved Issues

1. JSON validation by structural read only until P6 machine gate (schema_version).
2. diff-log fingerprints bytes/lines until P6-alt computes real sha256.
3. Local workspace `.agent/` tree lost to rewind; remote canonical — restore
   locally (file_history or remote sync) before in-place local framework edits.
4. routing.json `classifier` block: router.py budget fallbacks hardcoded pending
   hydrator consuming routing.json as single source (P4′ polish).
5. build_wiki determinism check compares two in-process builds; a subprocess-pair
   run (true byte-identical gate) lands with P6-alt's verify.py.

## Notes for Next Agent

- P6 hazard: workspace root `.git/` exists — inspect before any `git init`.
- Do: read `AGENTS.md` → `core/constitution.md` → your profile before acting.
- Do: diffs/appends only; journal everything (`logs/diff-log.jsonl`, spec 03).
- Don't: edit `core/` in a child; overrides go in marked `> @override` sections.
- Don't: run P6 steps without the node/tsc gate (constitution rule 4).
- The ledger's Ruling: lines are binding context — read them before deviating.
