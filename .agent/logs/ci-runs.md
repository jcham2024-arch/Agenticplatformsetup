# ci-runs

Append-only. One row per CI/remote run; result is success/failure, never "ok".

| run# | date | branch | sha | result |
|---|---|---|---|---|
| 46568656722 | 2026-11-30 | main | c601788 | failure — typescript job: stale examples/01-router-query/expected.json (meta.execution_mode) |
| 46720125506 | 2026-12-01 | main | 07b056a | success — 9/9 jobs (security hardening + stale golden fix) |
| 46721147185 | 2026-12-01 | main | 66bb82c | success — 9/9 jobs (docs close-out) |
| 47486393348 | 2026-12-05 | main | 0355ce5 | failure — rebuild gate: seq gap (5 -> 0), corrupt raw mcp_call ledger records |
| 47548337697 | 2026-12-05 | main | f5aaad6 | failure — same seq gap (5 -> 0) |
| 47552327699 | 2026-12-05 | main | 43c2e87 | failure — stale tests/golden/rebuild/state.json (pre-repair state; ledger itself fixed) |
| 47553026131 | 2026-12-05 | main | 2fa0349 | success — wrap-up + refreshed rebuild golden |
| 47553487193 | 2026-12-05 | main | a70475d | success — ci-runs bookkeeping |
| 47567496037 | 2026-12-05 | main | 9a0877f | success — hardening pass v0.3.2 (15/15 TS suites, 6/6 py gate suites) |
| 47700988810 | 2026-12-06 | main | 8d95fa1 | failure — lint + TS verify: build evidence committed as .json without schema_version |
| 47701993621 | 2026-12-06 | main | 6441fb6 | success — audit-2 pass v0.3.3 (ledger lock, loop_signal, MCP client timeout) |
| 47725891155 | 2026-12-07 | main | cdbee1c | success — v0.4.0 vendor-agnostic extension namespace |
