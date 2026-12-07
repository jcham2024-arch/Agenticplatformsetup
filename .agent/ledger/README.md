# ledger/ — append-only event stream (spec 13)

`events.jsonl` — one JSON object per line, UTF-8, never rewritten (constitution
rule 11). This is the SESSION-state WAL; `logs/diff-log.jsonl` is the FILE-state
WAL. A file mutation appears in both.

Event types: `session_start`, `user_input`, `route_decision`, `thinking`, `text`,
`tool_call`, `tool_result`, `error`, `spec_gap`, `turn_end`, `session_end`.
Extension events are namespaced (`ext.<vendor>.<event>`, vendor-chosen) and
preserved-then-ignored here.

Line shape:

```json
{"schema_version":1,"id":"<uuid4>","run_id":"<run>","turn":3,"seq":12,
 "ts":"<iso8601>","type":"<type>","payload":{...}}
```

- `seq` monotonic per file; `id` uuid4; `run_id` groups a session.
- `route_decision.payload` = typed RouteDecision (spec 10) — invariant 3.
- `tool_result.payload` carries a real exit code + output reference — invariant 2.
- `spec_gap.payload` = `{spec_file, section, ambiguity, options[]}` — and the agent
  STOPS (invariant 6; workflow: `behaviors/workflows/handling-a-spec-gap.md`).
- `meta.backfill: true` marks entries reconstructed from an earlier run that
  predates the ledger (honesty rule 5 — never pretend the ledger was live then).
- Corruption (gap/mismatch) = stop and report, never skip (constitution rule 3).
