# sidecars.md — sidecar for src/sidecars.ts

## Purpose

TS port of `.agent/tools/sidecars.py` (spec 11; invariant 8): every src
`.ts` over ~40 lines has an adjacent same-name `.md` sidecar holding
purpose/rationale/invariants; code change + sidecar update land together.
Drift fails the build.

## Design rationale

- `scan()` returns (violations, checked) exactly like the twin; the check
  message format `"<rel>: <n> lines but no sidecar <name>.md"` is identical.
- Dot-directories are skipped during the walk (the twin skips them via the
  rel.parts filter for node_modules/dist/.git; the TS walk also skips
  hidden dirs, a superset with the same observable result for this repo).

## Invariants enforced

- Invariant 8: `sidecarsCheck` over the repo `src/` fails when any >40-line
  `.ts` lacks its `.md` sidecar — CLI exit 1.

## Edge cases

- Line count = `split("\n").length` (equivalent to the twin's
  `count("\n") + 1`; both report trailing-newline files correctly).
- `.ts` without read permission surfaces as a violation-free throw — the
  CLI wraps gate errors, so it degrades to exit 1 with a message.

## Related

- `tests/ts/sidecars.test.ts` — missing-sidecar violation + passing case.
- Python twin: `.agent/tools/sidecars.py`; convention: spec 11 §sidecars.
