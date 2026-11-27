# AGENTS.md — workspace entrypoint

Read in order, then act:

1. `.agent/core/agent.md` — runtime contract (adapt the Environment facts section to
   this workspace before first use — marked ADAPT).
2. `.agent/core/constitution.md` — hard rules. Violations are build failures.
3. `.agent/profiles/<your role>.md` — what you own and how you work.
4. `.agent/behaviors/workflows/` — the runbook for your task type.

Roles: **conceptualizer** (human-facing) and **taskmaster** (subagent-facing). Messages
are typed — see `.agent/core/protocol.md`.

Edit rule: existing files change only as diffs or appends; every mutation is journaled
to `.agent/logs/diff-log.jsonl`. See `.agent/contracts/edit-protocol.md`.

Index: `CONTEXT.md` — "not listed = not authority." Stamped from the
file-agent-framework; base version in `.agent/FRAMEWORK.json`.
