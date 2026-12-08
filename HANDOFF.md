# HANDOFF

## State

- Workspace: AGENT (`/storage/emulated/0/AGENT`), shell + git available.
- Cloud home: github.com/jcham2024-arch/Agenticplatformsetup — `main` @ **f4aba46**
  (audit-fixes wave A, COMMITTED BUT NOT PUSHED), preceded by `961a61c` (v0.4.0 CI
  bookkeeping), `cdbee1c` (**v0.4.0** vendor-agnostic extension namespace, CI
  `47725891155` green, tag pushed), `6441fb6`/`e017a6a` (**v0.3.3** audit-2 pass,
  CI `47701993621` green, tag pushed).
- v0.4.1 IN PROGRESS (uncommitted in the working tree): the external
  Studio-audit remediation, wave B. Everything is green in this tree — tsc 0,
  TS suites all pass, Python gates 8 suites pass, both verifiers 0 failures,
  router parity PASS, rebuild gate + golden identical, wiki `--check`
  deterministic, `git diff --check` clean. REMAINING: journal entries
  (`aps-0077+`), wiki/CHANGELOG/version bump to 0.4.1, commit + push
  (`f4aba46` and the new commit together), CI run read, `ci-runs.md`, tag.

### Wave B (uncommitted, all verified by tests where stated)

| Fix | Files | Evidence |
|---|---|---|
| MCP client: timer cleared on settle; a crash AFTER initialize rejects pending requests too; `close()` ends stdin and awaits exit | `src/mcp-client.ts` | 7/7 tests incl. new CLI round-trip |
| MCP client (Python): a dead server is detected via `poll()` instead of waiting out the timeout | `.agent/tools/mcp_client.py` | gates OK |
| Export invariants: `downgradeFrame` preserves `turn` and never lowers `schema_version` (Math.max) | `src/export.ts` | gate 14 green |
| Rebuild validation: missing `schema_version`/`id`/`ts` = CORRUPTION (both runtimes); `expect: null` rejected | `src/rebuild.ts`, `.agent/tools/rebuild.py` | gate 13 green |
| Loop-detector parity: an omitted `tool` field (`undefined`) no longer counts as "the same action" (`!= null`) | `src/loop-detector.ts`, `tests/ts/loop-detector.test.ts` | TS test asserts no intent_gap |
| Wiki parity: Python `search.json` now `ensure_ascii=False` (ADR-0004) matching TS raw UTF-8; `doc.page` escaped in nav hrefs in BOTH generators; `wikiCheck` compares resolved absolute paths of files the build wrote | `.agent/tools/build_wiki.py`, `src/wiki.ts`, `tests/ts/wiki.test.ts` | new byte-parity test (execFileSync; `execSync` broke on the stale /bin/sh path) |
| Verify twin: `src/verify.ts` now scans `src/`+`tests/` with the CI regexes and adds the `no-vendor-brands` gate (was Python-only drift); scanning rules extracted to `src/verify-scans.ts` + sidecar | `src/verify.ts`, `src/verify-scans.ts`, `src/verify-scans.md` | both verifiers 0 failures |
| Cap split: `mcp-client.ts` 210→157 lines; `routeWithMcp`/`McpServerConfig`/`loadMcpConfig`/`clientFor` moved to new `src/mcp-matching.ts` + sidecar | `src/mcp-client.ts`, `src/mcp-matching.ts`, `src/mcp-matching.md`, `src/mcp-cli.ts` (imports), `src/mcp-client.ts` re-exports `routeWithMcp` | sidecars --check green |

### Wave A (committed `f4aba46`)

`mcp serve` exit bug (TS server could never serve); containment escapes
(symlink + nonexistent child, dangling symlinks — component-by-component
resolution matching Python realpath, in both runtimes); JSON-RPC 2.0 input
validation in both servers (-32600/-32602 shapes, required tool fields);
ledger lockfile records owner PID + nonce (stale breaks can no longer delete
a live lock), seq-less lines no longer reset the chain, unterminated final
lines refuse the append. Details: `CHANGELOG.md` `[Unreleased]` (to be
re-cut as 0.4.1), commit message of `f4aba46`.

### Tooling lesson (recorded in memory `tooling-lessons` + `.harness/`)

LARGE edit payloads (multi_edit / edit_file) silently no-op — they report
success while changing nothing (confirmed on build_wiki.py, wiki.ts, verify.ts;
file_history proved nothing landed). RULE: one small edit per call, then grep
to confirm. Also: edit_file strips trailing newlines from `new_string`, so an
edit meant to add a blank line joins the next line — never end `new_string`
with a blank line. Shell sandbox blocks ad-hoc subprocess spawning (raw shell
commands); subprocess tests must live in a gates suite. `execSync` goes through
`/bin/sh`, which does not exist here — use `execFileSync`.

### Still open (user-visible)

1. Ship v0.4.1 (see above — tree is green, only the release ceremony remains).
2. `mcp-client.test.ts`'s new CLI round-trip test requires `dist/` to exist;
   `npm test` (tsc first) is the right path on a fresh clone.
3. Doc drift from the Studio audit remains un-fixed: README stale counts
   (12 suites/62 tests → 15/83; "Two roles" vs three; "no handshake" vs
   enforced initialize; "cached" claim at README:268 — cache deleted in
   v0.3.3), the 50-vs-51 routing-query count in `specs/15:54` + `src/router.ts:5`
   (golden says 51), `docs/adr/0005` + `specs/01` nested `src/` layout vs the
   flat tree, ADR-0002 embedded in ADR-0001, stale `tests/golden/sidecars.txt`
   (nothing reads it — delete), three stray `examples/*.md` files, and the EP
   conformance test still asserting only its own table
   (`tests/extension_points/ep_conformance_test.py`, `# noqa: E402` at line 78).
4. P7 paid side remains out of scope.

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
| 11 | Hook layer fix — landed | `.agent/core/{hooks,hook_bridge,ledger,executor}.py` — the shipped `PreToolUse` hook never fired and nothing called the registry; now argv-split, cwd-correct, non-zero exit = failure, wired into the executor, hooks ship empty so the tool surface works. Committed via `b319232` |
| 12 | README rewrite — closed | The standalone-README rewrite survived in `0355ce5`/`90785aa` edits; the separate `docs/modules/` deep dives were lost in a workspace rewind. README has no `docs/modules` links (verified), so nothing is broken — closed without recreating the files |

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
| registry/models.json tiers | deferred | P7 paid side; offline-first keeps providers unassigned by design — `status: deferred (P7)` recorded in the file |
| skills library | open | starts empty — settled (PLAN-2 §7, rationale in README/CONTRIBUTING) |
| 4 instruction MDs not attached | resolved-obsolete | ROUTER-EXECUTOR-REVISION, DEFAULT-STATE-PUNCHLIST, APEX-VERIFICATION-HARDENING, PROJECT-FAMILY-ARCHITECTURE — the files exist in no tree or remote; the built router supersedes them. Closing without attaching |
| Python-twin cross-check of loop fixtures | optional | gate 12 green on both runtimes' constants parity + fixtures; a direct python3 loop_detector.py pass over the same sessions would be belt-and-braces — skipped at wrap-up |
| `docs/modules/` deep dives | resolved-obsolete | lost in a workspace rewind; README has no `docs/modules` links (verified 2026-12-05) — closed without recreating the files |
| Extension-event naming | resolved 2026-12-06 | The namespace is vendor-agnostic: `ext.<vendor>.<event>`. The framework owns only the shape (`src/shared/types.ts`), the export downgrade strips any `ext.*` (`src/export.ts`, `isExtensionEvent`), and the vendor segment is the emitting product's choice — a third product needs no framework change. A `no-vendor-brands` verify gate keeps framework code free of vendor names. Released as v0.4.0 (MINOR: no released artifact ever emitted the retired prefixes) |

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

## Audit-2 pass (2026-12-05, v0.3.3)

Second ponytail audit found what the hardening pass made visible. All items
addressed; CHANGELOG `[0.3.3]` has the detail, `logs/builds/2026-12-05-audit2/`
the evidence.

1. **One ledger lock mechanism, no seq cache** — the `flock` fast path and the
   per-process `_LAST_SEQ` cache are gone; the `<path>.lock` sentinel is the
   only lock, so a Python writer and a TS writer exclude each other. Every
   append re-reads the last seq under the lock. Pinned by a cross-process gate
   (2 processes, 10 events, gapless).
2. **Script-loop chain wired** — `detect_script` had zero callers and nothing
   wrote `loop_signal`, so `loop_detect` always returned null. `run_script`
   now times the child (`duration_s`) and persists the signal through
   `loop_detector.persist_signal`.
3. **MCP client timeout** (30 s default, both runtimes) — a wedged but
   initialized server no longer hangs the session forever.
4. **Smaller fixes** — `UnknownTool` (-32602) vs an internal `KeyError`
   (-32603); the web UI answers 500 instead of dropping the socket; the memory
   cap comment says "result-bounded, not scan-bounded"; `constraints_shim` uses
   the shared loader (the tenth spec-loader copy is deleted); the `wa`
   docstring no longer promises a `replay` subcommand.

New: `.agent/tools/loop_signal_gates_test.py` (6 tests) + a TS timeout test.

## Hardening pass (2026-12-05)

Ponytail audit found 15 issues; all addressed (CHANGELOG `[Unreleased]` has the
full list). Highlights, in risk order:

1. Ledger write lock, both runtimes: the TS writer had no cross-process lock;
   a `<path>.lock` sentinel (O_EXCL, 5 s stale timeout, loud failure) now
   guards the read-last-seq + append pair on both sides — same algorithm,
   documented in `src/ledger.md`.
2. Protected paths: workspace-write `write_file` now DENIES the machine-managed
   stores (`.agent/ledger|logs|state|runs|registry|config`, `.git`).
3. PTC gate: `__import__`/`eval`/`exec`/`compile` calls and `importlib`
   imports are rejected; docstrings state best-effort (not a sandbox).
   RLIMIT_AS was tried and removed — it aborted children on Android; the
   timeout is the only resource guard (marked `shortcut:` in the source).
4. Bounded MCP responses (50 entries / 10 000 chars, both runtimes), server
   -32603 fault mapping, TS tool-adapter split (`src/mcp-tools.ts`).
5. `rebuild --file` multi-hunk replay + corruption stop on a malformed
   diff-log line. TS loop-detector and MCP client hardened; executor read
   caps; web UI escaping; verify.py's paid-leakage scan widened to `src/` +
   `tests/` with CI's call-site regex (checker twins excluded — L001).
6. `tools/_import.py`: one file-path module loader replaced nine copies.

New suites: `.agent/tools/hardening_gates_test.py` (10 tests),
`tests/ts/ledger.test.ts` (3 tests). Evidence in
`.agent/logs/builds/2026-12-05-hardening/`.

## Wrap-up pass (2026-12-05)

Scope: approved wrap-up plan (ledger repair, verification sweep, docs
reconciliation, deferred-status polish). Evidence, all fresh this session:

- TS build exit 0; TS tests 14/14 suites, 76/76 pass, 0 fail (14 files run
  directly — the `node --test` runner mode stays broken in this shell).
- Python gates 5/5 suites, 47 tests OK; TS verify 0 failures;
  `verify.py --fixtures` 0 failures; router parity PASS (51 routes);
  `git diff --check` exit 0.
- Ledger: 4 raw `mcp_call` records removed (approval in the Phase 2 section
  above); repair event `mcp-fix-20261204-01` seq 6 appended via the shared
  writer; `rebuild.py --from-events` green (last_seq 6, no gap).
- Framework fix found during the repair: `core/ledger.py::journal_lock` now
  degrades to single-writer when the filesystem lacks flock (OSError ENOSYS on
  Android FUSE) instead of failing every append in the primary environment.
- Docs reconciled with reality: rows 11–12 and the What-Remains table updated
  (hook fix landed in `b319232`; `docs/modules` deep dives lost in a rewind and
  closed as obsolete — README has no links to them; instruction MDs closed as
  obsolete — no tree or remote contains them).

Raw outputs: `.agent/logs/builds/2026-12-05-wrapup/`. Session log:
`.agent/logs/sessions/2026-12-05-wrapup.md`.
