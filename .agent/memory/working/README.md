# working/ — hot tier

The current session's working context: last 5 turns, active task, active constraints.
Injected at every turn and at session start; < 500 tokens at session start (spec 13
gate 1).

Regenerable: rebuilt from `.agent/ledger/events.jsonl` by `tools/rebuild.py`
(P6-alt). Nothing sacred lives here — treat as `state/` semantics.

At build time (no active run) this directory holds only this README. Runtime files,
when present, are named `<run-id>.md` and carry the schema below:

```markdown
---
run_id: <run-id>
updated: <ts>
active_task: <one line>
constraints: [<...>]
---
<last 5 turns, compressed — summary lines only, no raw transcripts>
```
