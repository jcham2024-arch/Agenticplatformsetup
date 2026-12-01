# float.md — sidecar for src/shared/float.ts

## Purpose

`pyFloat(n)` renders a number the way Python's `json.dumps(round(x, 1))` does.

## Contract

- Integral results keep one decimal: `75` renders as `"75.0"`, not `"75"`.
- Non-integral results render as-is: `68.6` renders as `"68.6"`.
- The value is rounded to one decimal first, matching Python's `round(x, 1)`.

## Why it exists

`JSON.stringify(75.0)` emits `75`; Python emits `75.0`. Any percentage or
score the framework emits must match the Python twin byte-for-byte, or the
router parity gate fails.

## Callers

- `src/router.ts` — `distributionJson` percentage fields.
- `src/loop-detector.ts` — `precision_pct`.

## ADR

- ADR-0004 — canonical JSON and float parity across both runtimes.
