# Example 1 — orient + plan

The smallest complete pass through the framework: an agent enters cold, navigates,
locks scope, and stops for approval. No mutations.

```text
1. Read AGENTS.md            -> pointer contract: read order, roles, edit rule
2. Read .agent/core/agent.md -> environment facts, stage loop, directory map
3. Read .agent/core/constitution.md -> 15 hard rules + stop triggers
4. Read .agent/profiles/conceptualizer.md -> your ownership (if human-facing)
5. Search .agent/logs/journal.md + .agent/memory/semantic/ for prior lessons
6. Read CONTEXT.md -> the index ("not listed = not authority")
7. State the goal in one paragraph; list out_of_scope
8. Write the SCOPE-LOCK (objective / constraints / out_of_scope / approvals_required)
9. STOP — await APPROVAL
```

Evidence of a correct run: the session log contains the SCOPE-LOCK before any
mutation; the diff log has zero entries (nothing was executed).

Validates: reading protocol (spec 05), stage 01/02 (spec 01), typed protocol
(spec 04). Run: any agent session; or `python3 .agent/bootstrap.py` first to
validate the seed.
