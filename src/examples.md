# examples.md — sidecar for src/examples.ts

## Purpose

Gate 15 (spec 15 §6): the three worked examples under `examples/` run
end-to-end and replay to their `expected.json` byte-for-byte (canonical
JSON). Proves the runtime's documented behavior stays true, not just that
unit fixtures pass.

## Design rationale

- The runner dispatches on the directory name and executes the same public
  functions the example's README documents (`route`, `detectLoops`+`worst`,
  `foldEvents`) — no parallel logic to drift.
- Comparisons use canonical sorted-key JSON so fixture key order never
  matters; the contracts stay byte-level.

## Invariants enforced

- Spec 15 gate 6: 3 examples run end-to-end; every example must match its
  expected output or the gate (and `verify`) fails.
- `expected.json` presence is required — an example without an expectation
  is not a worked example.

## Edge cases

- Unknown example directory names throw (fail loudly, rule 4).
- A fourth example directory would be gated too (>=3 check, not ==3).

## Related

- `examples/01-router-query`, `examples/02-stage-loop`, `examples/03-rebuild`.
- Wired as gate 15 in `src/verify.ts`; spec: specs/15-runtime-stdlib.md §6.
