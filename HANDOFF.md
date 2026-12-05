# HANDOFF

## State

- Workspace: AGENT (`/storage/emulated/0/AGENT`), shell + git available.
- Cloud home: github.com/jcham2024-arch/Agenticplatformsetup — `main` @ **66bb82c**
  (docs close-out for the security hardening pass). CI run `46721147185`: 9/9
  jobs green. Prior state: `07b056a` (security hardening, CI `46720125506`
  9/9 green), `26eed32` (NEXT-001 features, v0.3.0), `c601788`.
- Current work in the tree (not yet committed): the hook-layer fix from the
  architecture audit, and the README rewrite with per-module deep dives under
  `docs/modules/`.
- Execution record: `.agent/logs/sessions/2026-12-01-security-hardening.md` +
  git history.
- 2026-11-27 events: external repo review caught sha-rotated blob/path assignments
  in `7223c9df` (root + ~20 framework files held neighboring content) → repaired in
  `07ffd5b9` (verified by raw-content fetches); workspace rewind deleted local
  `.agent/` + root contract files → CONTEXT/HANDOFF restored from file-history,
  remote is canonical.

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
| 9 | Security hardening (2026-12-01, `07b056a`) | workspace containment (hydrator, wiki builder, web UI, read tools), ledger lock + seq cache, per-run PTC context, sidecar line count, verify gate 15 crash, MCP client process handling, stale example golden, `engines.node` >=20.13, `tests/ts/paths.test.ts` |
| 10 | Docs close-out (2026-12-01, `66bb82c`) | HANDOFF, ci-runs.md, INCIDENTS.md, session summary, CONTEXT/CHANGELOG refresh |
| 11 | Hook layer fix (in tree, uncommitted) | `.agent/core/{hooks,hook_bridge,ledger,executor}.py` — the shipped `PreToolUse` hook never fired and nothing called the registry; now argv-split, cwd-correct, non-zero exit = failure, wired into the executor, hooks ship empty so the tool surface works |
| 12 | README rewrite (in tree, uncommitted) | `README.md` rewritten as a self-contained guide (no references to other projects) + `docs/modules/` deep dives, one per subsystem |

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
| registry/models.json tiers | open | placeholders `unassigned` until the operator picks models |
| skills library | open | starts empty — settled (PLAN-2 §7, rationale in README/CONTRIBUTING) |
| 4 instruction MDs not attached | open | ROUTER-EXECUTOR-REVISION, DEFAULT-STATE-PUNCHLIST, APEX-VERIFICATION-HARDENING, PROJECT-FAMILY-ARCHITECTURE — superseded in part by the built router; review before attaching |
| Python-twin cross-check of loop fixtures | optional | gate 12 green on both runtimes' constants parity + fixtures; a direct python3 loop_detector.py pass over the same sessions would be belt-and-braces |
| `docs/modules/` deep dives | in tree, uncommitted | `README.md` links four files; only the index exists so far — the other three must land in the same commit or the links break |
| Extension-event naming | open | `apex.*` / `gemui.*` namespaces remain in `src/shared/types.ts`, `src/export.ts` and the export fixtures. The README now describes them generically. Renaming the namespaces is a wire-format change (MAJOR by this repo's own rules) and needs the user's decision |

## Unresolved Issues

1. JSON files (agents.json, models.json, routing.json, FRAMEWORK.json, template
   registry) are validated by structural read only — the `schema_version` gate
   checks presence, not the shape of every field.
2. diff-log fingerprints use bytes/lines, not sha256. Corrections live in
   sc-0004; the schema treats `uncomputed:offline` as an error — accepted and
   ledgered.
3. `docs/compatibility.md` still describes a three-way version matrix that
   names external products. It was left as-is because `PLAN-2.md` §5 and
   `specs/14` require that file to exist in that shape; the README no longer
   depends on it.
4. `specs/12-apex-merge.md` keeps its historical name and its references to
   external projects. It is a design record, not current-state documentation;
   renaming it would touch the docs manifest and the wiki golden.

## Notes for Next Agent

- The workspace root already contains a `.git/` directory — inspect it
  (`git status`, remote, history) before any `git init`; do not blindly re-init.
- `git pull` before starting if the device clone may be behind main.
- `node --test` runner mode is broken in the AndroidHarness shell (it injects
  `--heap-prof-interval` into execArgv). Run each compiled test file directly:
  `node dist/tests/ts/<name>.test.js`. CI uses `node --test` and passes.
- Do: read `AGENTS.md` → `core/constitution.md` → your profile before acting.
- Do: follow `.agent/contracts/edit-protocol.md` — diffs/appends only; journal everything
  (`logs/diff-log.jsonl` schema in `specs/03`).
- Don't: edit `core/` in a child; overrides go in marked `> @override` sections.
- Don't: run P6 steps without the node/tsc gate (constitution rule 4 — no silent
  fallback).
- Don't: trust a green claim without the CI run id — run 46568656722 was red
  while HANDOFF claimed it was green.

## Phase 1 agent-loop incident — TypeScript MCP CLI keepalive

During APS-FEATURES-001 Phase 1, the agent repeatedly edited the same
`src/cli.ts` MCP keepalive block without making a verified behavioral change.
The issue was that stdin lifecycle ownership was split between `src/cli.ts`
and `src/mcp-server.ts`: the CLI tried several equivalent combinations of
`process.exit`, `process.stdin.resume()`, and a `close` handler while the
server module already registered stdin `data`/`end`/`close` handlers. Because
each edit changed syntax rather than the root-cause hypothesis, the next
verification exposed another variation and triggered another edit.

This matched the framework's repetition signal: same file, same action,
similar result, with no change to the underlying hypothesis. The agent stopped
after the user identified the loop. The intended final ownership is:

- `src/mcp-server.ts` owns stdin framing, `data`/`end`/`close` handlers, and
  `process.stdin.resume()`.
- `src/cli.ts` validates `mcp serve` arguments and avoids immediate
  `process.exit(0)` for the successful server path.

To avoid repeating this failure:

1. Before editing a lifecycle boundary, identify the single owner of the
   resource. Do not register duplicate stdin or shutdown handlers.
2. After the second equivalent-looking edit, stop changing code. Re-read the
   full function and state the root-cause hypothesis before another edit.
3. Change the hypothesis between attempts. Equivalent rewrites are another
   loop, not a diagnosis.
4. Use one targeted verification command immediately after each edit. If the
   same symptom remains, inspect ownership and event ordering rather than
   toggling code.
5. Apply the loop workflow in `.agent/behaviors/workflows/handling-a-loop.md`:
   warning after the first repeated action, halt after the second, record the
   signal, and change approach before continuing.
6. Keep the failed variants out of the diff. The incident and intended shape
   belong here; only the verified final implementation belongs in source.

Phase 1 was not committed after this incident. The intended `undefined` return
for a successful `mcp serve` path in `src/cli.ts` received one clean recovery
verification: TypeScript initialize smoke exit 0, Python 40/40 feature tests,
8/8 MCP TypeScript tests, all 13 compiled TypeScript suites passed individually,
Python and TypeScript verifiers with 0 failures, route parity OK, and
`git diff --check` exit 0. Phase 1 may now be committed; Phase 2 still requires
separate approval.

## Phase 2 ledger repair — invalid `mcp_call` records

Phase 2 MCP CLI smoke calls wrote four `mcp_call` records directly to
`.agent/ledger/events.jsonl` without `seq`, `id`, or `ts`. The Python rebuild
gate correctly stopped with `seq gap (5 -> 0)`. The user explicitly approved
removing those four corrupt lines.

Repair rules:

1. Never append raw MCP events. Python uses `.agent/tools/mcp_ledger.py`, which
   delegates to `.agent/core/ledger.py::append_event`; TypeScript uses
   `src/ledger.ts`.
2. Both writers must fill `seq`, `id`, `schema_version`, and `ts` before the
   event reaches JSONL.
3. `AGENT_LEDGER` redirects test writes to a temporary ledger so the tracked
   ledger remains unchanged during verification.
4. After any MCP call smoke test, run `python3 .agent/tools/rebuild.py
   --from-events`; a seq gap is a failed gate, not a repairable warning.
5. The repair is recorded as ledger event seq 6, `mcp-fix-20261204-01`, with
   the user approval and original failure signature.

Phase 2 remains uncommitted until the ledger rebuild, all Python gates, all
compiled TypeScript suites, both verifiers, router parity, JSONL validation,
and `git diff --check` pass together. Phase 3 still requires separate approval.
