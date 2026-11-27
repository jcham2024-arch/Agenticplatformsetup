# Spec 13 — Tiered memory and event-sourced ledger (P3-mem)

Implements WA-APS-001 Addition 3 (tiered memory) and Addition 4 (event ledger with
rebuild). Fixes Flaw 1's "no hot tier" problem. Directories: `.agent/memory/`,
`.agent/ledger/`.

## memory/ — three tiers (hot → cold)

| Tier | Path | Content | Injection | Budget |
|---|---|---|---|---|
| working | `memory/working/` | current session: last 5 turns, active task, active constraints | every turn, at session start | < 500 tokens at start |
| episodic | `memory/episodic/` | session summaries indexed by `run-id`, SHA-chained | on demand — when the router asks "what did we do last session on X?" | per-query ceiling (spec 10) |
| semantic | `memory/semantic/` | distilled lessons, typed, YAML front matter | only when the router selects a lesson applying to the current task | per-lesson |

- Format (portability rule, WA-COMMERCIAL §4): markdown + YAML front matter,
  human-readable. No binary, no proprietary fields.
- Episodic chain: each summary names the previous `run-id` + `prev_sha`; the chain
  head is in `memory/episodic/index.json` (`schema_version` 1). A broken chain is a
  corruption stop (constitution rule 3), never a silent skip.
- Semantic lesson schema (front matter): `id`, `created`, `source` (session/run-id),
  `applies_to` (path or task-type globs), `lesson` (one line). Stage 04 writes
  lessons here AND to `logs/journal.md` (journal = human log; semantic = machine-
  queryable). P3-mem seeds ≥5 lessons from the P1–P5 build record.
- Working memory is regenerable from the ledger (rebuild, below) — it is `state/`
  semantics, not sacred log.

## ledger/events.jsonl — append-only event stream

One JSON object per line, UTF-8. Never rewritten (constitution rule 11). Event
types: `session_start`, `user_input`, `route_decision`, `thinking`, `text`,
`tool_call`, `tool_result`, `error`, `spec_gap`, `turn_end`, `session_end`.

```json
{"schema_version":1,"id":"<uuid>","run_id":"<run>","turn":3,"seq":12,
 "ts":"2026-11-27T12:00:00Z","type":"tool_call","payload":{...}}
```

- `seq` is monotonic per ledger file; `id` uuid4; `run_id` groups a session.
- `route_decision` payload is the typed `RouteDecision` (spec 10) — invariant 3.
- `tool_result` payload carries real exit code + output reference — invariant 2.
- `spec_gap` payload: `spec_file`, `section`, `ambiguity`, `options[]` — and the
  agent STOPS (invariant 6). Protocol: `behaviors/workflows/handling-a-spec-gap.md`.
- Namespaced extension rule (WA-COMMERCIAL §2.2): paid events use `apex.*` /
  `gemui.*` type prefixes; open source preserves and ignores them. New open-source
  event types are MINOR bumps; breaking payload changes are MAJOR.
- Relationship to `logs/diff-log.jsonl`: the diff log journals FILE mutations
  (specs/03); the ledger journals SESSION state. Both append-only, both
  schema-versioned. A file mutation appears in both (diff-log entry + the
  `tool_result`/`turn_end` that carried it).

## Rebuild

`tools/rebuild.py --from-events` (P6-alt, spec 15): folds `events.jsonl` left-to-
right into session state — transcript, route decisions, token counts, working
memory, file-state pointer (delegating per-file reconstruction to the diff log).
Gate: byte-identical state on 5 fixtures; deleting `memory/working/` + rebuilding
from the ledger restores it. Hash mismatch or gap = corruption stop (specs/03 rule).

## Schemas (constant, additive-only)

- `memory/episodic/index.json`: `{"schema_version":1,"head":"<run-id>","entries":[{"run_id","ts","sha","prev_sha","summary_ref"}]}`
- every event line carries `schema_version` (spec 01 invariant 6).

## Gates (authored P3-mem, executed P6-alt/CI)

1. `memory/working/` exists, < 500 tokens at session start.
2. `memory/episodic/index.json` chain verifies over ≥1 seeded run.
3. `memory/semantic/` has ≥5 lessons with valid front matter.
4. `events.jsonl` schema validation passes on every fixture (CI `test` job).
5. `rebuild.py` byte-identical ×5 (P6-alt gate; command + exit recorded then).
