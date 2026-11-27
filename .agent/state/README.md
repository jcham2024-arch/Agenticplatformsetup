# runs/ — durable run state

Per-task gate state. Unlike `state/`, this survives restarts (gates must survive a
crashed run).

- `runs/<task-id>/gate.json` — written when an APPROVAL/ESCALATION blocks a run
  (shape: `core/protocol.md` §Gates, schema_version 1).
- `runs/<task-id>/resume.json` — the validated resume value; removes the gate.
- A task's gate files are removed only after FINAL-REPORT. Never hand-edit a gate
  file; resume values are validated against the named response schema.
