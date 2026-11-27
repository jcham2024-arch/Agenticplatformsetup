# Contract — context budget

1. Always loaded: constitution + active profile only. Everything else loads on
   demand via `contracts/README.md` and the CONTEXT.md index.
2. References over inlining: point at files; never paste long documents into prompts.
3. Compact at stage boundaries, not arbitrary token thresholds: archive the stage's
   session-log tail to `logs/sessions/`, write a summary, snapshot state; the next
   stage loads the summary, never the raw log (Claude SDK PreCompact/PostCompact
   pattern, spec 09).
4. One registry, one index, one log — context duplicates forbidden (spec 01
   invariants).
5. Load-time ceiling (P6 `src/services/ContextRouter`): assembled context bundles are
   summed (bytes÷4) and checked against the active ceiling (default 25,000 tokens,
   per-role override in `config/routing.json`); over budget = truncate at slice
   boundaries and report with next_actions. Until P6: stage 01 states the files
   loaded and their sizes.
