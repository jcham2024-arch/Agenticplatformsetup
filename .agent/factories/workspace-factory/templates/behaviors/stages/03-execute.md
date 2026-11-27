# Stage 03 — execute

Goal: make the approved changes, journaled, nothing more.

Steps:

1. Work the plan steps in order. New files: create and journal (`op=add`). Existing
   files: targeted replace (unique anchor) or unified diff — never shell editing.
2. After every successful mutation, append the diff-log entry to
   `logs/diff-log.jsonl` immediately — before any other file work.
3. Append work/error entries to `logs/journal.md` as you go.
4. Durable steps: append `{stepId, status, result|error, ts}` records to the session
   log so a resume can skip completed steps.
5. Drift beyond scope, or a destructive action not in the SCOPE-LOCK: stop,
   ESCALATION with options.

Outputs: changed tree + complete diff-log + journal entries.

Exit criteria: every plan step done or explicitly ESCALATED; every mutation
journaled; no unscoped files touched.
