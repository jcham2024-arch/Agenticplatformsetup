# verify.md — sidecar for src/verify.ts

## Purpose

TS-side acceptance script (PLAN-2 §6 items 1–15): static checks (200-line
cap, JSON schema_version, no-paid-leakage, seed files) + the fixture gates
that live in this runtime (wiki --check, sidecars --check, routing,
loop, rebuild). `node dist/src/cli.js verify` runs with zero shell.

## Design rationale

- Same output shape as the Python twin (tools/verify.py): `[PASS]/
  [FAIL]/[DEFERRED] name: detail` lines and a final `N failure(s)`;
  exit 0 only when every runnable gate passed (rules 3/5 — never fabricate).
- Twin parity on scope: schema_version over dict-shaped .agent JSON only;
  no-paid-leakage over .agent/**/*.py with comment lines skipped; the twin's
  seed-file list. Deviating scope produced false positives on first RUN and
  was corrected to match.
- No-paid-leakage needles are composed the same way as the twin
  (split tokens) so the checker never matches its own source (L001).

## Invariants enforced

- Gates are executed, not asserted: each one calls the real implementation
  (runFixtures / runLoopFixtures / runRebuildFixtures / wikiCheck).
- Deferred items are printed as DEFERRED, never silently dropped.

## Edge cases

- Gate exceptions (unreadable fixture, missing dir) become FAIL lines with
  the error message, not crashes.
- `--no-fixtures` CLI flag skips gates 11–13 and prints them DEFERRED.

## Related

- `tests/ts/verify.test.ts` — 0-failure + gate-coverage assertions.
- Python twin: `.agent/tools/verify.py`; acceptance list: PLAN-2 §6.
