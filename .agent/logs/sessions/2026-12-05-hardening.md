# 2026-12-05 — hardening pass (v0.3.2)

Scope: all 15 ponytail-audit findings addressed. See CHANGELOG [0.3.2] and
HANDOFF "Hardening pass" for the change list; raw outputs in
`logs/builds/2026-12-05-hardening/`.

## Evidence (fresh, this session)

| Check | Command | Result |
|---|---|---|
| TS build | `node node_modules/typescript/lib/tsc.js` | exit 0 |
| TS tests | 15 suites run directly | 82 pass, 0 fail |
| Python gates | 6 *_gates_test.py suites (unittest discover) | 57 tests, 0 fail |
| TS verify | `node dist/src/cli.js verify` | 0 failures |
| Python verify | `python3 .agent/tools/verify.py --fixtures` | 0 failures |
| Router parity | `router --verify-fixtures` | PASS |
| Rebuild gate + golden | `rebuild.py --from-events` vs golden | exit 0, identical |
| Whitespace | `git diff --check` | exit 0 |

## Notes

- RLIMIT_AS memory cap for PTC scripts was implemented, then removed: it
  aborted children on Android (exit -6 at interpreter start). The timeout is
  the only resource guard; marked `shortcut:` in agentic_tools.py.
- The widened paid-leakage scan initially self-matched the checker twins
  (verify.py / src/verify.ts) — L001 lesson re-applied: needles composed, and
  the checker twins are excluded from their own scan.
