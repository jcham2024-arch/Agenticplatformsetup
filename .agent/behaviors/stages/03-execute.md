# Stage 02 — plan

Goal: a scope-locked plan, approved before any mutation.

Inputs: stated understanding from stage 01.
Loads: `edit-protocol.md` (what changes will be allowed), `core/protocol.md`
(message shapes).

Steps:

1. Draft the SCOPE-LOCK: `objective`, `constraints[]`, `out_of_scope[]`,
   `approvals_required[]`. Destructive/irreversible items MUST be listed here
   (constitution rule 6).
2. Produce the plan as steps with, per step: files touched, operation
   (add/diff/append), and how it will be verified (the check + expected outcome).
3. Send PLAN-READY (or, single-agent mode: write SCOPE-LOCK + plan into the session
   log before executing — the contract survives without an orchestrator).
4. Wait for APPROVAL. Amend on request; re-issue PLAN-READY after amendments.

Outputs: active SCOPE-LOCK + approved plan, recorded in the session log.

Exit criteria: scope locked, plan approved, gates named. Blocked? ESCALATION with
≥2 options and a recommendation.
