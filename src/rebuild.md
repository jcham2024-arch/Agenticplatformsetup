# rebuild.md — sidecar for src/rebuild.ts

## Purpose

TS port of `.agent/tools/rebuild.py --from-events` (specs 03/13): event-
sourcing lite — fold the ledger left-to-right into session state (per-run
event counts, type histogram, last seq). Gate 13: 5 event-stream fixtures
fold byte-identically; the test re-runs them 5x to prove determinism.

## Design rationale

- Fold output is serialized with an internal canonical (sorted-key, compact)
  JSON writer so the expected snapshot in each fixture compares byte-for-byte
  regardless of fixture key order.
- Determinism contract: no wall-clock reads; `ts` and every other field come
  only from the ledger events themselves (Review Focus 4 in the plan).

## Invariants enforced

- Constitution rule 3: seq gap or malformed event is a CORRUPTION error —
  never skipped, never repaired silently.
- Spec 13 schema: `LedgerEvent` from shared/types; unknown `run_id`/`type`
  fall back to "?" (matches the Python twin's setdefault behavior).

## Edge cases

- Empty event list → `{last_seq: 0, runs: {}}` (valid, not corruption).
- First event with seq != 1 → seq-gap error.
- Fixture without `events`/`expect` throws; the CLI surfaces an `error:`
  line (exit 1), never a raw stack.

## Related

- `tests/ts/rebuild.test.ts` — fold + gate-13 tests.
- `tests/fixtures/rebuild/` — 5 event streams with expected state.
- Python twin: `.agent/tools/rebuild.py`; ledger: `.agent/ledger/events.jsonl`.
