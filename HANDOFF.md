# HANDOFF

## State

- Workspace: AGENT (`/storage/emulated/0/AGENT`), file-tools-only session (no shell).
- Cloud home: github.com/jcham2024-arch/Agenticplatformsetup — `main` @ **1a104af**
  (P1–P5 build `7223c9df`, repair `07ffd5b9`, v2 ingestion `eb969b5`, P3-mem
  `21ca89e`, P2′+P4′ `09a752e`, P5′ `1a104af`; P6-alt in progress).
- Execution record: `.agent/logs/sessions/2026-11-26-p1-p5-build.md` + git history.
  (The SDD ledger was lost in a local workspace rewind; commits are the record.)
- 2026-11-27: sha-rotation repair; workspace rewind (remote canonical);
  WA-APS-001 + WA-COMMERCIAL-001 ingested; P3-mem, P2′, P4′, P5′ executed; P6-alt
  executed (bootstrap, rebuild, loop detector, verify, examples, EP conformance).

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
| 9 | P5′ (v2) | `tools/build_wiki.py` (--check determinism), `tools/sidecars.py` (--check), `docs-manifest.json` (22 pages), `docs/compatibility.md` |
| 10 | P6-alt (v2) | `.agent/bootstrap.py`, `tools/rebuild.py`, `tools/loop_detector.py`, `tools/verify.py`, `examples/1-3`, `tests/extension_points/ep_conformance_test.py`, `tests/README.md` |

## What Remains

| Task | Status | Notes |
|---|---|---|
| P1′–P6-alt authoring | done | every file of PLAN-2 §3 authored; all runnable gates scripted in tools/verify.py |
| Gate RUNS | pending | need shell/CI: verify.py, build_wiki --check, sidecars, rebuild, bootstrap, 50-fixture distribution, loop precision, rebuild x5, export fixtures |
| P6 | pending | TypeScript migration, byte-identical to P6-alt (spec 09); node/tsc gate first |
| P7 | paid side | Apex instantiation — out of scope here (docs/compatibility.md) |
| registry/models.json tiers | open | placeholders `unassigned` until operator picks models |
| skills library | open | starts empty — settled (PLAN-2 §7) |
| 4 instruction MDs not attached | open | PROJECT-FAMILY-ARCHITECTURE searched in WorkspaceAlpha newDocs/ — NOT FOUND; needs operator pointer. ROUTER-EXECUTOR-REVISION, DEFAULT-STATE-PUNCHLIST, APEX-VERIFICATION-HARDENING also unattached |

## Unresolved Issues

1. JSON validation by structural read only until CI runs (schema_version gate in
   ci.yml lint job is authored; first push to GitHub with the workflow will run it).
2. diff-log fingerprints bytes/lines until P6-alt rebuild computes real sha256.
3. Local workspace `.agent/` tree lost to rewind; remote canonical — restore
   locally (file_history or remote sync) before in-place local framework edits.
4. routing.json `classifier` block: router.py budget fallbacks hardcoded pending
   hydrator consuming routing.json as single source (P4′ polish).
5. build_wiki determinism check is in-process until verify.py adds a subprocess
   pair test.
6. rebuild.py anchored-replace replay is structural (single-occurrence anchors
   only); multi-hunk diffs replay correctly via git or the P6 TS repository —
   noted, fixture-gated.

## Notes for Next Agent

- P6 hazard: workspace root `.git/` exists — inspect before any `git init`.
- Do: read `AGENTS.md` → `core/constitution.md` → your profile before acting.
- Do: diffs/appends only; journal everything (`logs/diff-log.jsonl`, spec 03).
- Don't: edit `core/` in a child; overrides go in marked `> @override` sections.
- Don't: run P6 steps without the node/tsc gate (constitution rule 4).
- The ledger's Ruling: lines are binding context — read them before deviating.
