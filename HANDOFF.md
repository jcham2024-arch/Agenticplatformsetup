# AGENTS.md — workspace entrypoint

Read in order, then act:

1. `.agent/core/agent.md` — runtime contract: environment facts, stage loop, directory map.
2. `.agent/core/constitution.md` — hard rules. Violations are build failures.
3. `.agent/profiles/<your role>.md` — what you own and how you work.
4. `.agent/behaviors/workflows/` — the runbook for your task type.

Roles: **conceptualizer** (human-facing: owns communication, scope, approvals, results)
and **taskmaster** (plans, delegates, integrates; never talks to the human). Messages
between them are typed — see `.agent/core/protocol.md`.

Edit rule: existing files change only as diffs or appends; every mutation is journaled
to `.agent/logs/diff-log.jsonl`. See `.agent/contracts/edit-protocol.md`.

Index: `CONTEXT.md` is the authoritative file index — "not listed = not authority."
