# canonical.md — sidecar for src/shared/canonical.ts

## Purpose

The ONE JSON serializer both runtimes share (ADR-0004). Canonical form: sorted
keys recursively, no whitespace, one trailing newline per JSONL line.

## Design rationale

- Matches Python `json.dumps(obj, sort_keys=True, separators=(",", ":"))` —
  proven by tests/ts/canonical.test.ts.
- Float-naive by design: `JSON.stringify(75.0)` emits `75` vs Python `75.0`.
  Float-parity-critical emitters own their formatting (see src/router.ts
  `pyFloat`); this module never claims float parity.

## Invariants enforced

- ADR-0004: every JSON write in either runtime goes through canonical form
  before hashing or diffing.

## Edge cases

- Arrays preserve element order (only object keys sort).
- null / primitives pass through unchanged.

## Related

- ADR-0004 — the decision.
- `tools/canonical_json.py` — Python twin.
- `tests/ts/canonical.test.ts` — the suite.
