# HANDOFF

## State

- Workspace: AGENT (`/storage/emulated/0/AGENT`), file-tools-only session (no shell).
- Cloud home: github.com/jcham2024-arch/Agenticplatformsetup — `main` @ **af229530**
  (2026-11-30: P6 TypeScript runtime COMPLETE — gates 11–15 green, all 8 CLI
  subcommands live, npm test 54/54; see .agent/logs/sessions/2026-11-30-p6-completion.md
  and CONTEXT.md §B2). Prior state: P1–P5 + v2 ingestion + P3-mem + P2′/P4′/P5′/P6-alt.
- Execution record: `.agent/logs/sessions/2026-11-30-p6-completion.md` + git history.
- 2026-11-27 events: external repo review caught sha-rotated blob/path assignments
  in `7223c9df` (root + ~20 framework files held neighboring content) → repaired in
  `07ffd5b9` (verified by raw-content fetches); workspace rewind deleted local
  `.agent/` + root contract files → CONTEXT/HANDOFF restored from file-history,
  remote is canonical; WA-APS-001 + WA-COMMERCIAL-001 ingested (PLAN-2.md, specs
  13–15, BUILD-STEPS §v2, scaffolding).

## Committed Changes (built this session)

| # | Change | Files |
|---|---|---|
| 1 | P1 core contract | `AGENTS.md`, `.agent/core/{agent,constitution,protocol}.md`, `.agent/{README.md,VERSION}` |
| 2 | P2 structure | `registry/` (2), `profiles/` (4), `contracts/` (6), `behaviors/stages/` (4), `behaviors/workflows/` (4) |
| 3 | P3 state + logs | `logs/` (4 files + `sessions/`; `builds/` lands at first build output), `state/` (2), `runs/` (2), `benchmarks/` (2), `config/routing.json`, `FRAMEWORK.json`, `.env.example` |
| 4 | P4 factories | `workspace-factory/` (README + 18 templates), `role-factory/README.md` |
| 5 | P5 verification | `CONTEXT.md`, edit dry run (`specs/_selfcheck-seed.md` + diff-log sc-0001…0004), session summary, this file |
| 6 | P3-mem (v2) | `memory/` 3 tiers + 6 lessons + episodic chain, `ledger/events.jsonl` (backfilled), spec-gap + loop workflows (BUILD-STEPS §v2 steps 5–7) |
| 7 | P6 TS runtime (2026-11-30) | `src/` 11 modules + sidecars, `tests/ts/` 11 suites (54 tests), fixtures (routing/loops/rebuild/export/hydrator), `examples/` 3, gates 11–15 green, all 8 CLI subcommands live — commits 83e25058…af229530 |
| 8 | NEXT-001 features (2026-11-30) | MCP stdlib server+client, permission presets + executor (EP-8), PTC (`agentic_tools`), hooks, replay, Web UI, gate 16 (20 tests) — version 0.3.0, CI `feature-gates` job; see CONTEXT §B3 |

## PUSHED — CI GREEN (2026-12-01)

`26eed32` was already on origin (`c601788` was the remote head), so the older
"PENDING PUSH" note was stale. Its CI run was **red**, not green: the
`typescript` job failed on the stale `examples/01-router-query/expected.json`
(`meta.execution_mode` was added by NEXT-001 but the golden was never
updated), which also failed verify gate 15.

Fixed and pushed in `07b056a` — security hardening pass:
- workspace containment (hydrator, wiki builder, web UI, read tools)
- ledger append lock + seq cache; per-run PTC context files
- sidecar line count, verify gate 15 crash, MCP client process handling
- stale example golden; `engines.node` >=20.13
- new suites: `tests/ts/paths.test.ts` (7), `.agent/tools/security_gates_test.py`
  (gate 16 now 30 tests across 4 suites)

CI run `46720125506` on `07b056a`: **9/9 jobs green**. Local: TS 62/62,
Python gates 30/30, `verify.py --fixtures` 0 failures, TS verify 0 failures.

## What Remains

| Task | Status | Notes |
|---|---|---|
| P7 Apex instantiation | out of scope | paid side; recorded in docs/compatibility.md |
| registry/models.json tiers | open | placeholders `unassigned` until operator picks models |
| skills library | open | starts empty — settled (PLAN-2 §7, rationale in README/CONTRIBUTING) |
| 4 instruction MDs not attached | open | ROUTER-EXECUTOR-REVISION, DEFAULT-STATE-PUNCHLIST, APEX-VERIFICATION-HARDENING, PROJECT-FAMILY-ARCHITECTURE — superseded in part by the built router; review before attaching |
| Python-twin cross-check of loop fixtures | optional | gate 12 green on both runtimes' constants parity + fixtures; a direct python3 loop_detector.py pass over the same sessions would be belt-and-braces |

## Unresolved Issues

1. JSON files (agents.json, models.json, routing.json, FRAMEWORK.json, template
   registry) are validated by structural read only — no parser offline; machine
   validation is P6 (`schema_version` gate). Evidence: ledger flags per file.
2. diff-log fingerprints use bytes/lines, not sha256 (no shell). Corrections live in
   sc-0004; schema treats `uncomputed:offline` as an error until P6 — accepted,
   ledgered.
3. `plans` stale refs fixed pre-build (duplicate step 17, path renames) — pushed
   fix not yet re-synced to GitHub (repo has pre-fix BUILD-STEPS/PLAN).

## Notes for Next Agent

- P6 hazard: the workspace root already contains a `.git/` directory — inspect it
  (`git status`, remote, history) before any `git init`; do not blindly re-init.
- Device clone behind main — `git pull` before the next Termux session.

- Do: read `AGENTS.md` → `core/constitution.md` → your profile before acting.
- Do: follow `.agent/contracts/edit-protocol.md` — diffs/appends only; journal everything
  (`logs/diff-log.jsonl` schema in `specs/03`).
- Don't: edit `core/` in a child; overrides go in marked `> @override` sections.
- Don't: run P6 steps without the node/tsc gate (constitution rule 4 — no silent
  fallback).
- The ledger's Ruling: lines are binding context — read them before deviating.
