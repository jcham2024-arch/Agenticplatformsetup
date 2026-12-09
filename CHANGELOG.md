# Changelog

All notable changes to `Agenticplatformsetup`. Format: Keep a Changelog; semver
per PLAN-2 §5 (MAJOR breaks session/ledger/RouteDecision/EP schemas; MINOR adds
EPs/fields/profiles; PATCH otherwise).

## [Unreleased]

## [0.4.1] - 2026-12-07

### Fixed (2026-12-07, Studio-audit remediation)

Wave A (commit `f4aba46`):

- `mcp serve` exited immediately — `runMcpCmd` returned 0, so the CLI called
  `process.exit(0)` before stdin was read; the TypeScript MCP server could
  never serve. It now returns `undefined` for serve (the stdin close listener
  owns exit); dead `tool._server` assignment removed; subprocess round-trip
  test added.
- Containment: TypeScript resolved symlinks only one level deep, so a
  symlinked directory plus a nonexistent child escaped the workspace, and both
  runtimes allowed a dangling symlink pointing outside. Components now resolve
  one by one like Python's non-strict realpath, dangling links resolve to
  their target, and `..` applies to the resolved location.
- JSON-RPC 2.0 validation in both servers: non-object message, wrong or
  missing `jsonrpc` version and `"id": null` are invalid requests (-32600), a
  message without an id is a notification, params/arguments must be objects
  (-32602), and the declared required tool fields are enforced instead of
  being coerced to empty strings.
- Ledger: the lockfile records owner PID + nonce, so a stale break can no
  longer delete another process's live lock and release only removes our own;
  a line without a numeric seq no longer resets the chain to seq 1; an append
  onto an unterminated final line is refused instead of merging records; the
  false-positive malformed-line test was rewritten to write one.

Wave B (this release):

- MCP client, both runtimes: the request timer is cleared when the answer
  arrives; a server crash after `initialize` now rejects the pending requests
  instead of leaving them to time out; `close()` ends stdin and awaits exit;
  the Python client detects a dead server via `poll()` instead of waiting out
  the timeout.
- Export invariants: `downgradeFrame` preserves the original `turn` (it used
  to regroup events) and never lowers `schema_version` (additive-only).
- Rebuild validation, both runtimes: missing `schema_version`, `id`, or `ts`
  is a CORRUPTION stop, and an `expect: null` fixture is rejected.
- Loop-detector parity: an omitted `tool` field (`undefined` in JSON) no
  longer counts as "the same action" in TypeScript.
- Wiki generators now agree byte-for-byte: Python `search.json` uses
  `ensure_ascii=False` (ADR-0004), `doc.page` is escaped in nav hrefs in both
  generators, and `wikiCheck` compares resolved absolute paths of the files
  the build itself wrote.
- Verify twin parity: `src/verify.ts` now scans `src/` + `tests/` with the CI
  call-site regexes and adds the `no-vendor-brands` gate, matching
  `tools/verify.py` (the scanning rules live in the new `src/verify-scans.ts`).
- 200-line cap satisfied by the repo's split convention:
  `src/mcp-matching.ts` (routeWithMcp, config, clientFor) split out of
  `mcp-client.ts`; `mcp_validation_gates_test.py` split out of
  `feature_gates_test.py`.

## [0.4.0] - 2026-12-06

### Changed (2026-12-06, extension namespace)
- The ledger extension namespace is now vendor-agnostic: `ext.<vendor>.<event>`
  (e.g. `ext.apex.merge`, `ext.gemui.render`). The framework owns only the
  shape — any `ext.*` event is preserved and ignored by the open build, and
  the export downgrade strips it while renumbering `seq`/`turn`. The vendor
  segment belongs to the emitting product, so a third product no longer needs
  a framework change (which used to be a MAJOR bump).
- `src/export.ts`: `isPaidEvent` → `isExtensionEvent` ("paid" is a commercial
  framing this framework does not own).
- `src/shared/types.ts`: `LedgerEventType` now carries `ext.${string}` instead
  of the two hardcoded vendor prefixes.

### Added (2026-12-06, extension namespace)
- A `no-vendor-brands` verify gate: framework code (`.agent/**/*.py`,
  `src/**/*.ts`) must not name a vendor. Fixtures and historical logs may.

### Notes
- No migration is owed: the retired prefixes were never emitted by a released
  artifact (the paid side has not shipped) and the tracked ledger contains no
  extension events.
- MINOR by `specs/13-memory-ledger.md` ("new event types are MINOR bumps").

## [0.3.3] - 2026-12-05

### Fixed (2026-12-05, audit-2 pass — ponytail audit)
- Ledger write safety, both runtimes: the lockfile sentinel is now the ONE
  mechanism (the `flock` fast path is gone — a flock-locked Python writer and a
  lockfile-guarded TS writer did not exclude each other), and the per-process
  seq cache was deleted: every append re-reads the last seq under the lock, so
  two processes appending to one ledger keep the chain gapless (pinned by a
  new cross-process gate).
- Script-loop detection was a dangling chain: `detect_script` had no callers
  and nothing ever wrote a `loop_signal`, so the MCP `loop_detect` tool always
  returned null. `run_script` now times the child (`duration_s`) and persists
  the signal through `loop_detector.persist_signal`.
- The MCP client hung forever on an initialized-but-silent server; requests
  now time out (30 s default, configurable) in both runtimes — Python
  `select`, TypeScript `Promise.race`.
- The MCP server reported a tool's internal `KeyError` as "unknown tool";
  an unknown tool is now `UnknownTool` (-32602) and an internal fault falls to
  -32603, matching the TypeScript twin.
- The web UI's request handler crashed the connection on a handler fault; it
  now answers 500 and keeps serving.

### Changed (2026-12-05, audit-2 pass)
- `constraints_shim.py` uses the shared `tools/_import.py` loader (the tenth
  copy of the spec-loader is gone); `wa`'s docstring no longer promises a
  `replay` subcommand (replay is standalone `tools/replay.py`).
- The memory-query cap comment now states what it is: result-bounded, not
  scan-bounded (both runtimes scan the tier to find matches).

### Added (2026-12-05, audit-2 pass)
- `.agent/tools/loop_signal_gates_test.py` (6 tests: cross-process ledger
  append, loop_signal persistence, MCP client timeout) and a TypeScript
  client-timeout test.

## [0.3.2] - 2026-12-05

### Fixed (2026-12-05, hardening pass — ponytail audit)
- Ledger write safety, both runtimes: the TS writer had no cross-process lock
  (a concurrent append duplicated a seq, which rebuild treats as corruption);
  it now uses the same `<path>.lock` sentinel algorithm as the Python flock
  fallback. A wedged lock fails the append loudly instead of racing.
- `write_file` under workspace-write could overwrite the append-only stores
  (ledger, logs, state, runs, registry, config) and `.git`; those
  machine-managed paths are now denied by the preset.
- The PTC "offline" gate was bypassable with `__import__`, `eval`, `exec`,
  `compile`, or `importlib`; those call/import shapes are now rejected, the
  boundary is documented as best-effort (not a sandbox), and the timeout is
  the only resource guard (RLIMIT_AS aborted children on Android, so no
  memory cap ships).
- `memory_query` is capped (50 entries, 10 000 chars per entry, explicit
  `[truncated]` marker) in both runtimes; the MCP server maps unexpected tool
  faults to JSON-RPC -32603 instead of dying, and the TS server splits its
  tool adapters into `mcp-tools.ts` (protocol file stays under the cap).
- `rebuild --file` applies every `-/+` pair of a diff-log entry (multi-hunk
  edits reconstructed wrong content) and stops as CORRUPTION on a malformed
  diff-log line instead of a traceback.
- TS loop-detector tolerates a turn record without `text` (parity with the
  Python default); the TS MCP client skips a malformed server line instead of
  dying; the executor's `read_file` caps at ~2 MB and `glob` skips vendored
  dirs; the web UI escapes `seq`; MCP clientInfo versions read `.agent/VERSION`
  instead of a hardcoded 0.3.0.
- `verify.py`'s paid-leakage scan now also covers `src/` and `tests/` with the
  CI's call-site regex (checker twins excluded), so local verify is as wide as
  CI.

### Changed (2026-12-05, hardening pass)
- `.agent/tools/_import.py` is the one file-path module loader; nine tools
  dropped their copy-pasted loader blocks (core/ keeps its own for layering).
- New: `.agent/tools/hardening_gates_test.py` (10 tests), `src/mcp-tools.ts`
  + sidecar, `tests/ts/ledger.test.ts` (3 tests).

## [0.3.1] - 2026-12-05

### Fixed (2026-12-05, wrap-up)
- `core/ledger.py` could not append on Android FUSE: `journal_lock` raised
  `OSError: Errno 38` from `flock`, so the shared ledger writer failed in the
  framework's primary environment. The lock now degrades to single-writer when
  the filesystem does not support flock.
- The tracked ledger carried 4 raw `mcp_call` records without `seq`/`id`/`ts`
  (the rebuild gate correctly stopped with `seq gap (5 -> 0)`). Removed per the
  approval recorded in HANDOFF Phase 2; repair event `mcp-fix-20261204-01`
  (seq 6) appended through the shared writer; `rebuild.py --from-events` green.
- Docs reconciled with the actual tree state (HANDOFF rows 11–12, What-Remains
  table; details in HANDOFF "Wrap-up pass (2026-12-05)").
- `registry/models.json` provider tiers marked `deferred (P7)` instead of the
  ambiguous `unassigned` (offline-first keeps providers unassigned by design).

### Added (2026-12-02, APS-FEATURES-001 Phase 2)
- Initialize-aware stdlib MCP clients for Python and TypeScript.
- `wa mcp discover` and `wa mcp call`; calls record server, tool, and result
  without arguments.
- Deterministic MCP route candidates that preserve the configured server name.
- TypeScript and Python route parity while preserving the local routing golden.

### Added (2026-12-02, APS-FEATURES-001 Phase 1)
- Four-tool stdlib MCP server: `route_decision`, `loop_detect`, `memory_query`,
  and `ledger_read`.
- Read-only tiered memory query restricted to `.agent/memory`.
- Python `wa mcp serve --transport stdio` dispatcher and TypeScript CLI twin.
- TypeScript MCP server parity tests.

### Fixed (2026-12-01, architecture audit — hook layer)
- The configured `PreToolUse` hook never fired. Its command was passed as a
  single argv entry, so `python3 .agent/hooks/deny_shell.py` failed with
  ENOENT, and the fallback ran a file literally named that string (rc=2,
  empty stdout) — which was read as "allow". The hook has never denied
  anything. The command is now split into argv and runs with the workspace
  root as cwd; a non-zero exit is a failure, never a silent allow.
- Nothing called the hook registry: the executor had no hook path, so a
  configured deny gated nothing. The executor now fires `PreToolUse` before
  the permission check, honors `deny` and `ask`, applies a hook's
  `updatedInput` to both the permission check and the tool, and journals
  `hook_denied` / `hook_ask` / `hook_failed`.
- A hook that fails is still non-blocking, but it is no longer invisible —
  the failure is returned and journaled.
- `hooks.py` no longer imports the executor; the dependency is one-way.
- `executor.py` crossed the 200-line cap with the wiring. The journal moved
  to `core/ledger.py` and the hook bridge to `core/hook_bridge.py`
  (executor.py 237 -> 165 lines).

### Changed (2026-12-01, architecture audit — hook layer)
- `config/hooks.json` ships an empty hook list. The permission preset is the
  enforced boundary; hooks are an optional layer for per-tool policy. The
  default no longer denies `run_command`, a tool the framework exposes.
- Gate 16 is now 32 tests across 4 suites.

### Fixed (2026-12-01, security hardening pass)
- Workspace containment: the hydrator, the wiki builder, and the Web UI now
  resolve paths through one rule and refuse anything outside the workspace
  (`src/shared/paths.ts`, `permissions.resolve_inside`). Symlinks are resolved
  before the check.
- Read tools (`read_file`, `ripgrep`) are workspace-scoped under read-only and
  workspace-write presets; relative paths resolve against the workspace root,
  not the process cwd.
- Ledger append caches the last seq and takes an exclusive file lock, so
  concurrent writers cannot duplicate or skip a seq.
- PTC runs get one context file each (`state/runs/<run_id>.json`); two
  concurrent runs no longer overwrite each other's permission preset.
- Sidecar line counting no longer counts the trailing newline, so a file at
  exactly 40 lines no longer fails the build.
- Verify gate 15 records a FAIL check instead of crashing when the examples
  directory is broken.
- `examples/01-router-query/expected.json` gained `meta.execution_mode` — it
  was stale since NEXT-001, which left gate 15 and the examples suite red.
- MCP client: fixed the placeholder process assignment, and closing a client
  now closes its pipes and waits for the process.
- `engines.node` is now `>=20.13` to match `readdirSync({recursive:true})`.

### Changed (2026-12-01, security hardening pass)
- `pyFloat` moved to `src/shared/float.ts` (router re-exports it).
- `examples.ts` and `rebuild.ts` import the shared canonical serializer
  instead of holding private copies.
- CI pins Node 20.13.

### Added (2026-12-01, security hardening pass)
- `tests/ts/paths.test.ts` — workspace containment for the helper, hydrator,
  and wiki builder.
- `.agent/tools/security_gates_test.py` — permission scoping, hydrator
  traversal, Web UI path check, per-run context isolation, ledger seq, and an
  MCP client/server round-trip. Gate 16 is now 30 tests across 4 suites.

### Added (2026-11-30, NEXT-001 phases 1-7)
- MCP stdio server + client, stdlib-only (JSON-RPC 2.0, protocol 2026-07-28,
  stateless): tools route_decision / loop_detect / ledger_read; client
  discovers and calls external servers via .agent/config/mcp.json.
- Permission presets + executor surface (EP-8 reference impl):
  .agent/core/permissions.py (read-only / workspace-write / full-access) and
  executor.py — every tool call permission-checked then journaled.
- Programmatic Tool Calling: .agent/tools/agentic_tools.py — model-written
  scripts batch tool calls, only the printed JSON result reaches the model
  (Anthropic code-execution pattern); AST import gate, 30s timeout, preset
  enforced per call; router gains deterministic execution_mode; loop detector
  gains a script surface (runtime threshold, repeated errors, no progress).
- Lifecycle hooks: .agent/core/hooks.py — PreToolUse/PostToolUse/
  PostToolUseFailure/SessionStart command hooks with the real Claude Code
  decision schema (hookSpecificOutput.permissionDecision), deny > ask > allow.
- Session replay: .agent/tools/replay.py — renders a run from the ledger
  (--step/--json/--expand).
- Stdlib-only Web UI: .agent/tools/web.py — read-only ledger/session/memory/
  wiki/route/script pages on 127.0.0.1:3080 (http.server, no deps).
- Gate 16 (verify.py --fixtures): 20 acceptance tests across phases 1-7
  (3 suites, *_gates_test.py); CI feature-gates job + MCP smoke check.

### Added (2026-11-30, audit APS-AUDIT-002-R1)
- CI `typescript` job now live on GitHub (typecheck + full npm test suite +
  router parity vs golden) — the Termux-verified suite is enforced on every
  push/PR; `python-baseline` golden diff also landed (was authored P6.1, never
  pushed). tests/golden/ committed.
- Version 0.2.0 (package.json + .agent/VERSION) — P6 milestone (MINOR per
  PLAN-2 §5).
- README front page updated to the true state (P6 complete, both runtimes
  green) — audit B2.

### Fixed (2026-11-30, audit)
- `# noqa` suppressions removed from .agent tooling (no-suppression
  invariant): verify.py catches (OSError, json.JSONDecodeError) explicitly;
  bootstrap.py broad catch kept with a plain-English why-comment — audit B5.

### Added (2026-11-30)
- TypeScript runtime P6 complete (spec 09/15): src/ modules router, shared
  (types, canonical), loop-detector, rebuild, hydrator, wiki, sidecars,
  bootstrap, verify, export, examples — all eight CLI subcommands live
  (`node dist/src/cli.js`), zero runtime deps (ADR-0003). Gates 11–15 all
  green with recorded operator runs: routing parity, loop precision 100.0
  (10 fixtures), rebuild byte-identical x5, upgrade/downgrade export
  round-trip, 3 worked examples end-to-end. `npm test` = 54/54.
- Gate 12 closed: tests/fixtures/loops/ (8 loop / 2 clear sessions).
- Gate 13 closed (TS side): tests/fixtures/rebuild/ (5 event streams).
- Gate 14 closed: tests/fixtures/export/ (mixed + open-only frames).
- Gate 15 closed: examples/01-router-query, 02-stage-loop, 03-rebuild.
- constraints.py assert_all fixed (see Fixed).

### Fixed (2026-11-30)
- .agent/prompts/constraints.py assert_all computed missing = registry −
  provided, so hydrator's own defaults always raised (latent; twin never
  RUN before). Corrected to provided − registry per docstring intent.
- tests/ts golden resolution from compiled dist/tests/ts path; two review
  tests corrected (fuzzyMatch tokenization; rule-tier preemption).

### Added (2026-11-27)
- `.agent/` framework built through P5: core contract (constitution, protocol,
  runtime contract), registry, profiles, contracts, stages + workflows, factories
  (workspace + role) with 18-file template tree, skills index, benchmarks, config,
  logs (diff-log WAL), state, runs. (commits 7223c9df, repaired 07ffd5b9)
- Ingested `AGENTICPLATFORMSETUP-UPGRADE.md` + `COMMERCIAL-ARCHITECTURE.md`:
  PLAN-2.md (revised phases 0→P1′→P3-mem→P2′→P4′→P5′→P6-alt→P6→P7), specs 13–15
  (memory+ledger, extension points, stdlib runtime), spec revisions (integrator
  role, runtime invariants, cascade classifier tier, stdlib wiki, EP boundary),
  BUILD-STEPS v2, docs/extension-points.md, CI workflow, LICENSE/CHANGELOG/
  CONTRIBUTING/.gitignore, docs/adr/0001, docs/DIAGNOSTIC-P0.md.

### Fixed
- Blob/path misassignments in the 7223c9df tree (sha rotation during hand-assembled
  tree JSON) — every path re-bound to its verified blob (07ffd5b9); root files
  (AGENTS.md/CONTEXT.md/HANDOFF.md) restored to correct content.
