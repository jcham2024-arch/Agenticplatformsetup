# protocol.md — Message contract (conceptualizer ↔ taskmaster)

Messages are DTOs: transport shapes at the boundary, no domain logic inside.
Payloads are typed (P6: Zod schemas in `src/domain/messages.ts`). Until P6, the
shapes below are the contract; agents write them as markdown blocks in the session
log and gate files.

## Messages

| Type | Direction | Payload (required fields) |
|---|---|---|
| SCOPE-LOCK | conceptualizer → taskmaster | `objective`, `constraints[]`, `out_of_scope[]`, `approvals_required[]` |
| PLAN-READY | taskmaster → conceptualizer | `plan[]`, `open_questions[]`, `estimated_steps` |
| APPROVAL | conceptualizer → taskmaster | `decision: approve\|amend`, `amendments[]`, `scope_lock_ref` |
| STATUS | taskmaster → conceptualizer | `done[]`, `next[]`, `blockers[]` |
| ESCALATION | taskmaster → conceptualizer | `options[≥2]`, `recommendation`, `blocked_on` |
| FINAL-REPORT | taskmaster → conceptualizer | `result`, `evidence[]` (command → exit code / path), `logs[]` |

Rules:

1. A task starts only under an active SCOPE-LOCK. Drift beyond scope = ESCALATION,
   not improvisation.
2. Destructive or irreversible actions inside scope still require APPROVAL
   (constitution rule 6).
3. FINAL-REPORT without evidence is a protocol violation (constitution rule 5).
4. Every ESCALATION carries ≥2 options and a recommendation — the recipient should
   be able to answer, not investigate.

## Gates (interrupts)

APPROVAL and ESCALATION persist `.agent/runs/<task-id>/gate.json`:

```json
{"schema_version":1,"task_id":"<id>","type":"APPROVAL","stage":"03-execute",
 "payload":{},"response_schema":"<schema name>","created_at":"<ts>"}
```

The run blocks. Resume arrives as `.agent/runs/<task-id>/resume.json`, validated
against the named response schema before the run continues. Gate files are durable,
tiny, and removed only after FINAL-REPORT. Stages are idempotent: on resume a stage
re-runs from its top and skips steps that already have success records in the
session log (spec 09).

## inputFilter

Each message type declares how much session history the receiving role sees:
conceptualizer sees taskmaster's summaries (not raw worker transcripts); taskmaster
sees the SCOPE-LOCK and its own session log. `transfer_to_<role>` exists only
between these two roles (spec 09).
