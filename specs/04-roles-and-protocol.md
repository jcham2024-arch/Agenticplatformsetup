# Spec 04 — Roles and message protocol

Role set (revised by WA-APS-001 Flaw 4 fix): **conceptualizer + taskmaster +
integrator**, plus TEMPLATE for future specialists. Specialists are added when a
repeated need appears, never pre-built. Each profile ships as `.md` + `.yaml` pair
(gate: 3+3 + TEMPLATE).

## Roles

### conceptualizer (human-facing)
- Owns ALL human communication: clarifies intent, locks scope, presents results.
- Never delegates human conversation to subagents.
- Performs stage 01 (navigate) and stage 02 (plan) for any human request; issues the
  scope lock; grants approvals that gates require.
- Decides escalate-vs-act: destructive, publishing, or scope-changing decisions go to
  the human (constitution rule).

### taskmaster (subagent-facing)
- Planning, supervision, integration, synthesis. Never talks to the human directly;
  communicates through STATUS/ESCALATION messages the conceptualizer relays.
- Executes stage 03 (execute) under an approved scope lock; hands outputs to the
  integrator for stage 04 (verify).
- Folds the dispatcher/manager role of the Alpha framework: one role plans, delegates,
  and integrates worker inputs; no separate manager profiles.

### TEMPLATE.md
Contract for future specialists: name, owner, inputs, outputs, allowed tools, the two
protocol messages it may send/receive. A profile that cannot fill the template is not
created.

### integrator (verification-facing, added by WA-APS-001)
- Merges worker outputs, runs the verifier, owns the final acceptance check: reads
  the diff log, runs checks, decides done-or-loop-back (the RUN-PROTOCOL discipline
  previously overloaded onto taskmaster).
- Owns the loop-detector response: `warning` logged, `halt` stops the session and
  notifies the human (spec 15).
- Smallest role, most critical: no delegation, no scope changes — verification only.

Profiles subclass core/ (Layer Supertype): they inherit the constitution and runtime
contract and add only role-specific behavior. Protocol messages are DTOs — transport
shapes at the boundary, never carrying domain logic.

## Ownership table (profiles/README.md)

| Area | Owner |
|---|---|
| Human communication, scope, approvals | conceptualizer |
| Plans, delegation, dispatch | taskmaster |
| Integration, verification, acceptance, loop response | integrator |
| Rules/, stages/ content | taskmaster (edits via protocol below) |
| logs/, benchmarks/ | taskmaster |
| factory/, profiles/ | conceptualizer |

## Message protocol (conceptualizer ↔ taskmaster)

Typed messages, from Alpha's protocol.md (kept because it is load-bearing):

| Type | Direction | Meaning |
|---|---|---|
| SCOPE-LOCK | conceptualizer → taskmaster | Approved objective + constraints; taskmaster may not exceed it |
| PLAN-READY | taskmaster → conceptualizer | Plan + open questions, awaiting approval |
| APPROVAL | conceptualizer → taskmaster | Go, with any plan amendments |
| STATUS | taskmaster → conceptualizer | Progress + what changed; no approval needed |
| ESCALATION | taskmaster → conceptualizer | Blocked or decision needed; includes options + recommendation |
| FINAL-REPORT | taskmaster → conceptualizer | Result, evidence (commands + exit codes), journal/log paths |

Rules:

1. A task starts only under an active SCOPE-LOCK. Drift beyond scope = ESCALATION, not
   improvisation.
2. Destructive or irreversible actions inside scope still require APPROVAL
   (constitution: escalate, don't guess).
3. FINAL-REPORT must cite evidence (exact commands, exit codes, file paths); claims
   without evidence are a protocol violation (constitution: report honestly).
4. Every ESCALATION carries ≥2 options and a recommendation — the recipient should be
   able to answer, not investigate.
5. Gates are interrupts (LangGraph semantics): an APPROVAL/ESCALATION persists
   `.agent/runs/<task-id>/gate.json` and blocks; resume arrives as `resume.json`,
   validated against a typed response schema; stages re-run idempotently, skipping
   completed steps. Message payloads are typed (Zod in src/domain/messages.ts, P6) with
   an inputFilter policy deciding how much session history the receiving role sees.
6. In a single-agent session (no real subagents), the same messages become the
   agent's self-discipline: the agent writes the SCOPE-LOCK and PLAN-READY content into
   the session log before executing. The contract survives without an orchestrator.

## Why three roles hold up (evidence)

WA-APS-001 Flaw 4: two roles make taskmaster a god-role (planning + supervision +
integration + verification). The hierarchical-orchestration evidence splits manager
(global planning, dispatch) from executor verification: taskmaster decomposes and
dispatches; integrator merges, verifies, and gates on acceptance. RUN-PROTOCOL
discipline lives in the integrator.

Anthropic's orchestrator-workers pattern: one role decomposes and delegates, workers
execute, results synthesize — fits multi-file work; strong systems add exactly what this
protocol has: scope lock, approval gates, escalation. LangGraph supervisor implementations
converge on the same shape. Additional roles (reviewer, researcher) plug in as TEMPLATE
profiles when benchmarks show a need — not before.
