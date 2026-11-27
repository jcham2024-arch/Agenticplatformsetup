# Profile — TEMPLATE (specialist contract)

Copy this file to create a specialist role. A profile that cannot fill every section
is not created (spec 04). Specialists are added when benchmarks show a repeated need,
never pre-built.

```markdown
# Profile — <name>

Subclass of core/. <human-facing or subagent-facing: specialists are always
subagent-facing; they report to the taskmaster.>

## Owns
- <one area or capability; no ownerless power>

## Never
- <the boundaries>

## Inputs
- Receives: SCOPE-LOCK (+ any STATUS context the taskmaster passes)
- Allowed tools: <from registry/agents.json tools list>
- Model tier: <tier id from registry/models.json>

## Outputs
- Sends: STATUS, ESCALATION, FINAL-REPORT (to the taskmaster only)

## Done means
- <the evidence a FINAL-REPORT must carry for this role>
```

Registration: add an entry to `.agent/registry/agents.json` (schema per spec 09
descriptor) with `status: "specialist"`, and a row in `profiles/README.md`.
