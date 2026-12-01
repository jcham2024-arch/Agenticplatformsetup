# Session — security hardening pass (2026-12-01)

## Scope

Audit findings 1–17 from the full-repo ponytail audit, plus the pre-existing
red CI discovered at baseline.

## What changed

Containment (audit 1, 2, 3):
- `src/shared/paths.ts` — `resolveInside(base, candidate)`, symlinks resolved
  before the check, returns null on escape. Python twin:
  `permissions.resolve_inside`.
- Hydrator (TS + Python) skips targets outside the workspace and survives a
  stat/read race.
- Wiki builder (TS + Python) refuses a manifest `src` or `page` that escapes
  the root.
- Web UI `/wiki/` route uses `commonpath`, not string `startswith` — a sibling
  directory `wiki-other` was reachable before.

Permissions and executor (audit 6, 7, 11):
- `read_file` and `ripgrep` are workspace-scoped under read-only and
  workspace-write. Before, read-only allowed reading any path on the device.
- Relative paths resolve against `workspace_root`, not the process cwd — the
  old containment check tested a different tree than the write used.

Concurrency (audit 4, 5):
- Ledger append caches the last seq and takes an exclusive file lock, so
  concurrent writers cannot duplicate or skip a seq. Before, every append
  re-read the whole ledger (O(n) per event).
- PTC runs get one context file each (`state/runs/<run_id>.json`); before,
  every run overwrote the same `.agent/config/run.json`, so two concurrent
  runs could swap permission presets.

Correctness and gates (audit 8, 10, 17):
- Sidecar line count no longer counts the trailing newline — a file at exactly
  40 lines was falsely flagged as missing its sidecar.
- Verify gate 15 records a FAIL check instead of crashing the whole run.
- `engines.node` is `>=20.13` to match `readdirSync({recursive:true})`; CI pins
  Node 20.13.

Lean (audit 13, 14, 15):
- `pyFloat` moved to `src/shared/float.ts` (router re-exports it).
- `examples.ts` and `rebuild.ts` import the shared canonical serializer
  instead of holding private copies.
- Removed the unused `_inside_workspace` helper.

## Plan deviations

- **S9 dropped.** The audit claimed `seq` restarts per run. specs/03 and the
  ledger README both say `seq` is a monotonic counter per file. The global
  check is correct; no change made.
- **Audit 13 was wrong.** `mcp_client.py` is not dead code — it is a shipped
  CLI feature (CHANGELOG, feature table, `__main__`). The real gap was that
  nothing exercised it. Kept the file, fixed its placeholder process
  assignment and its `close()` leak, and added a client/server round-trip
  test.
- **Orphan MDs kept.** `examples/*/README.md` are required by
  `tests/ts/examples.test.ts`; deleting them breaks a test. The three
  `examples/N-*.md` tutorials and `tests/README.md` are unindexed but carry
  real content, so they were left in place.

## Pre-existing red found at baseline

`examples/01-router-query/expected.json` was stale since `26eed32` added
`meta.execution_mode`. CI run `46568656722` on `c601788` was **red** on the
typescript job because of it — the HANDOFF claim of "9 jobs green" was false.
Fixed in the same pass.

## Verification

| Check | Result |
|---|---|
| TS suites (12 files, run individually) | 62/62 pass |
| Python gate suites (4 files) | 30/30 pass |
| `python3 .agent/tools/verify.py --fixtures` | 0 failures |
| `node dist/src/cli.js verify` | 0 failures |
| rebuild golden diff | byte-identical |
| router parity vs golden | byte-identical |
| MCP stdio smoke | pass |
| 200-line cap + sidecar scan | 15 ts files, 0 violations |
| CI run 46720125506 (`07b056a`) | 9/9 jobs green |

`node --test` runner mode is broken in the AndroidHarness shell (it injects
`--heap-prof-interval` into execArgv); each suite was run directly instead.
CI runs the same files through `node --test` on Node 20.13 and passes.

## Journal

`.agent/logs/diff-log.jsonl` entries sec-0001…sec-0009.
