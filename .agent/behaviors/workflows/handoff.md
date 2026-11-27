# Workflow — handoff (session to session)

For: ending a session with work open, or transferring to another agent.

Format: root `HANDOFF.md` (Apex shape):

- Branch/State: where the work stands (workspace, commit sha when git exists).
- Committed Changes: table — change | file | description.
- What Remains: table — task | status | notes.
- Unresolved Issues: numbered, with evidence (exact error, file, line).
- Notes for Next Agent: do/don'ts learned this session.

Rules: never hand off code a check flags as broken without saying so (Apex
INCIDENTS lesson); update HANDOFF.md in the same change as the state it describes;
the diff-log + session summaries are the backing detail — HANDOFF points at them,
never restates them.
