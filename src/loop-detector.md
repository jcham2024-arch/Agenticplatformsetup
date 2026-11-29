# loop-detector.md — sidecar for src/loop-detector.ts

## Purpose

TS port of `.agent/tools/loop_detector.py` (spec 15 Addition 2). Stateless
detector over recent session-log turns: stagnation, failure_persistence,
repetition, intent_gap. `warning` → ledger; `halt` → session stops, human
notified (invariant 7). The INTEGRATOR owns the response (spec 04).

## Design rationale

- Constants mirror the Python twin exactly: `STAGNATION_N=3`, `FAILURE_N=2`,
  `REPETITION_N=3`, `REPETITION_WINDOW=6`, same STRONG_PHRASES list — the
  gate-12 fixtures must classify identically in both runtimes.
- Repetition keys on `(tool, tool_args)` joined with `\u0000` to avoid
  delimiter collisions in a Map key.
- `runLoopFixtures` emits canonical sorted-key JSON; `precision_pct` goes
  through `pyFloat` so Python `json.dumps` bytes match (ADR-0004 ruling).

## Invariants enforced

- Invariant 7: `halt` findings exist so the session can stop (handled by the
  executor; this module only reports).
- Deterministic: same turns → same signals, always; no wall-clock reads.

## Edge cases

- Sessions < 2 turns: no signals (matches Python).
- All-null `tree_sha`+`status` over 3+ turns counts as stagnation (null ==
  null) — clear-session fixtures must give distinct shas.
- Weak fillers ("hmm", "but", "however") never trigger intent_gap.
- Fixture without a `turns` array throws; the CLI turns that into an
  `error:` line (exit 1), never a raw stack.

## Related

- `tests/ts/loop-detector.test.ts` — signal + gate-12 tests.
- `tests/fixtures/loops/` — 10 sessions (8 loop / 2 clear).
- Python twin: `.agent/tools/loop_detector.py`; gate 12: specs/15 §2.
