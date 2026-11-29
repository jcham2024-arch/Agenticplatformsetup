# hydrator.md — sidecar for src/hydrator.ts

## Purpose

TS port of `.agent/tools/hydrator.py` (spec 15 Addition 1): deterministic
context assembly — role prefix + files the RouteDecision names + sidecars +
working memory, 0 LLM tokens. Enforces the token ceiling with truncation +
notice, never a silent drop (spec 10).

## Design rationale

- Same envelope contract as the Python twin: `[route=R files=N est_tokens=T]`
  head, one part per line, optional `\n[TRUNCATED: ...]` tail.
- `estTokens = bytes/4` (BYTES_PER_TOKEN=4), floored over the TOTAL like the
  twin's `sum(bytes) // BYTES_PER_TOKEN` integer math.
- `assertAll` ports prompts/constraints.py: an unresolved constraint key is a
  loud failure, never a silent fallback (constitution rule 4).

## Invariants enforced

- Invariant 3: refuses to run without a typed `RouteDecision` carrying a
  route — throws `hydrator requires a typed RouteDecision (invariant 3)`.
- Token ceiling: over-ceiling bundles truncate at file boundaries; the first
  excluded file is named in the notice.

## Edge cases

- Missing target files are skipped (Python twin's `is_file` check), not an
  error.
- `meta.targets` absent → empty bundle with a valid envelope head.
- Ceiling 0 → nothing fits; empty files list, truncated=true.

## Related

- `tests/ts/hydrator.test.ts` — invariant-3, assembly, ceiling, determinism.
- `tests/fixtures/hydrator/` — small bundle fixtures.
- Python twin: `.agent/tools/hydrator.py`; envelope contract: `.agent/prompts/`.
