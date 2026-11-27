# HANDOFF

## State

- Workspace: AGENT (`/storage/emulated/0/AGENT`), file-tools-only session (no shell).
- Cloud home: github.com/jcham2024-arch/Agenticplatformsetup (`main` @ 36aebaf —
  plan + specs + instructions; the built framework below is NOT yet pushed).
- Execution record: `.superpowers/sdd/BUILD-STEPS/progress.md` (SDD ledger).

## Committed Changes (built this session)

| # | Change | Files |
|---|---|---|
| 1 | P1 core contract | `AGENTS.md`, `.agent/core/{agent,constitution,protocol}.md`, `.agent/{README.md,VERSION}` |
| 2 | P2 structure | `registry/` (2), `profiles/` (4), `contracts/` (6), `behaviors/stages/` (4), `behaviors/workflows/` (4) |
| 3 | P3 state + logs | `logs/` (4 files + `sessions/`; `builds/` lands at first build output), `state/` (2), `runs/` (2), `benchmarks/` (2), `config/routing.json`, `FRAMEWORK.json`, `.env.example` |
| 4 | P4 factories | `workspace-factory/` (README + 18 templates), `role-factory/README.md` |
| 5 | P5 verification | `CONTEXT.md`, edit dry run (`specs/_selfcheck-seed.md` + diff-log sc-0001…0004), session summary, this file |

## What Remains

| Task | Status | Notes |
|---|---|---|
| P6 git init + .gitignore | blocked | needs shell |
| P6 node/tsc gate | blocked | verify before any `src/` work; absent ⇒ stop and ask |
| P6 TypeScript `src/` | blocked | specs 01+09 (domain/repositories/services/cli) |
| P6 validators + generators | blocked | check-lines, build-graph, build-wiki (+llms.txt), framework-sync, stamp |
| P6 hooks + gate watcher | blocked | edit-protocol enforcement at tool boundary |
| Push framework to GitHub | awaiting operator | built tree per CONTEXT.md (~75 files) via Git Data API (same method as 36aebaf) |
| registry/models.json tiers | open | placeholders `unassigned` until operator picks models |
| skills library | open | starts empty per PLAN §9 recommendation |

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
- Do: read `AGENTS.md` → `core/constitution.md` → your profile before acting.
- Do: follow `.agent/contracts/edit-protocol.md` — diffs/appends only; journal everything
  (`logs/diff-log.jsonl` schema in `specs/03`).
- Don't: edit `core/` in a child; overrides go in marked `> @override` sections.
- Don't: run P6 steps without the node/tsc gate (constitution rule 4 — no silent
  fallback).
- The ledger's Ruling: lines are binding context — read them before deviating.
