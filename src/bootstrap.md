# bootstrap.md — sidecar for src/bootstrap.ts

## Purpose

TS port of `.agent/bootstrap.py` (spec 15, Flaw 1 fix): drop-in entry —
validates the seed (required contract files + CONTEXT.md ↔ tree both ways),
builds the wiki, prints readiness. Exit 0 = ready; exit 1 = validation
failure with the report (no silent fallback — rule 3).

## Design rationale

- Same required-file list and same messages as the twin, including the
  exact readiness line asserted in the tests (it is also what verify2 log
  line 9 recorded from the Python run — cross-runtime parity).
- Rule-10 informational note kept: unindexed files are a NOTE, not an error
  (§B lists per-area, not full paths).
- Wiki build delegates to `buildWiki` (src/wiki.ts) — the TS twin of
  build_wiki.py — so bootstrap works with zero shell/Python.

## Invariants enforced

- Constitution rule 3: missing seed file or CONTEXT.md = hard failure with
  `ERROR:` lines; nothing is built on a failed seed.
- Seed validation is read-only; the only writes are wiki outputs.

## Edge cases

- VERSION missing → `vunknown` header (twin parity).
- CONTEXT.md references pointing at real files under `.agent/` with a `/`
  in the sub-path count as indexed; bare `.agent/...` mentions do not.

## Related

- `tests/ts/bootstrap.test.ts` — readiness line + version header.
- Python twin: `.agent/bootstrap.py`; seed contract: `.agent/core/agent.md`.
