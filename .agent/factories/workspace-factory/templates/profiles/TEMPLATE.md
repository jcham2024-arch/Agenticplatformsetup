# Profile — TEMPLATE (specialist contract)

Copy this file to create a specialist role. A profile that cannot fill every section
is not created. Specialists are added when a repeated need appears, never pre-built.

```markdown
# Profile — <name>

Subclass of core/. Specialists are subagent-facing; they report to the taskmaster.

## Owns
- <one area or capability; no ownerless power>

## Never
- <the boundaries>

## Inputs
- Receives: SCOPE-LOCK (+ any STATUS context the taskmaster passes)
- Allowed tools: <from registry/agents.json tools list>

## Outputs
- Sends: STATUS, ESCALATION, FINAL-REPORT (to the taskmaster only)

## Done means
- <the evidence a FINAL-REPORT must carry for this role>
```

Registration: add an entry to `.agent/registry/agents.json` with
`status: "specialist"`, and a row in the profiles ownership table.
