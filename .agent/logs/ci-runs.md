# ci-runs

Append-only. One row per CI/remote run; result is success/failure, never "ok".

| run# | date | branch | sha | result |
|---|---|---|---|---|
| 46568656722 | 2026-11-30 | main | c601788 | failure — typescript job: stale examples/01-router-query/expected.json (meta.execution_mode) |
| 46720125506 | 2026-12-01 | main | 07b056a | success — 9/9 jobs (security hardening + stale golden fix) |
