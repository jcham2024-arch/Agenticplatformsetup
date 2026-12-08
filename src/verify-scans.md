# verify-scans.md — sidecar for src/verify-scans.ts

## Purpose

The code scans behind the verify gates: the paid-leakage scan and the
vendor-brand scan. Split out of `src/verify.ts` so both files stay under the
200-line cap and the rules live in one place.

## Contract

- `scanPaidLeaks(root)` — loose needles over `.agent/**/*.py` (comment lines
  skipped) plus the CI call-site regexes over `src/` and `tests/` (comment
  lines skipped; `node_modules`, `.git`, `dist`, `__pycache__` ignored).
  Returns `"file:line"` hits.
- `scanVendorBrands(root)` — framework code (`.agent/**/*.py`, `src/**/*.ts`)
  must not contain a vendor brand followed by a dot. Fixtures, tests-as-data
  and historical logs may name vendors.

## Invariants

- Twin parity: `.agent/tools/verify.py` enforces the same rules with the same
  file scopes and skip rules, and reports the same check names.
- Every needle is composed at runtime, so this file never matches its own
  source (L001: a grep gate must not contain its own needle).
- The checker twins (`tools/verify.py`, `src/verify.ts`, `src/verify-scans.ts`)
  are excluded from the paid-leakage scan.

## Callers

- `src/verify.ts` — static checks "no-paid-leakage" and "no-vendor-brands".
