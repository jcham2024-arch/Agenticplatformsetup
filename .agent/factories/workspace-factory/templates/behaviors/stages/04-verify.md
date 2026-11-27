# Stage 02 — plan

Goal: a scope-locked plan, approved before any mutation.

Steps:

1. Draft the SCOPE-LOCK: `objective`, `constraints[]`, `out_of_scope[]`,
   `approvals_required[]`. Destructive/irreversible items MUST be listed here.
2. Produce the plan as steps with, per step: files touched, operation
   (add/diff/append), and how it will be verified.
3. Send PLAN-READY (single-agent mode: write SCOPE-LOCK + plan into the session log
   before executing).
4. Wait for APPROVAL. Amend on request; re-issue PLAN-READY after amendments.

Outputs: active SCOPE-LOCK + approved plan, recorded in the session log.

Exit criteria: scope locked, plan approved, gates named. Blocked? ESCALATION with
≥2 options and a recommendation.
