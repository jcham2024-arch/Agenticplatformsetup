# Workflow — handling a spec gap (invariant 6)

For: any moment the spec is insufficient to determine the correct action.

1. STOP. Do not guess, do not improvise, do not "make it work" (constitution
   stop triggers; WA-APS-001 Addition 5).
2. Emit a `spec_gap` ledger event (append to `.agent/ledger/events.jsonl`):

```json
{"schema_version":1,"id":"<uuid4>","run_id":"<run>","turn":<n>,"seq":<m>,
 "ts":"<iso8601>","type":"spec_gap",
 "payload":{"spec_file":"<path>","section":"<heading>",
            "ambiguity":"<what the spec fails to answer>",
            "options":[{"option":"<A>","consequence":"<...>"},
                       {"option":"<B>","consequence":"<...>"}]}}
```

3. The payload must carry ≥2 resolution options with consequences — the human
   should be able to answer, not investigate (protocol rule 4).
4. Notify the human (ESCALATION in two-role mode; plain report in single-agent
   mode) and end the turn. Nothing else proceeds.
5. Resolution: the human updates the SPEC (not the agent's plan) — the spec is the
   authority the plan argues from. The update lands as a diff + diff-log entry.
6. Retry: on the next turn, re-read the updated spec section and continue. The
   `spec_gap` event stays in the ledger — history is never edited.

Backfill note: `meta.backfill: true` marks entries reconstructed from an earlier
run that predates the ledger (honesty rule 5).
