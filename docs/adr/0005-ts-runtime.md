# ADR-0005 — TS runtime module map (P6.2)

- Status: accepted (2026-11-28)
- Context: APS-P6-001 I5 requires one CLI mirroring the Python tools.
- Decision: `src/cli.ts` dispatches eight subcommands with the SAME names, flags,
  and exit codes as the Python tools: `bootstrap`, `router`, `hydrator`, `rebuild`,
  `loop-detector`, `build-wiki`, `sidecars`, `verify`. Module layout:
  `src/shared/` (canonical.ts, types), `src/router/`, `src/hydrator/`,
  `src/ledger/`, `src/memory/`, `src/rebuild/`, `src/loop_detector/`, `src/wiki/`,
  `src/sidecars/`, `src/bootstrap/`, `src/verify/`. `node dist/cli.js` is the
  alternative entry; `bootstrap.py` stays the default (PLAN-2 §8).
- Consequences: dist/ is gitignored build output; sidecars required for every src
  file >40 lines (invariant 8). Cost if wrong: a mismatched subcommand name breaks
  parity gates — caught by G7–G13.
