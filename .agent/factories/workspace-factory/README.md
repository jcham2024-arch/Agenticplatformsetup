# workspace-factory — stamp out a child agent workspace

Abstract Factory + prototype stamp-out (spec 08). `templates/` is the skeleton;
`FRAMEWORK.json` (workspace `.agent/FRAMEWORK.json`) tracks the template version.

## Procedure (manual until P6 `src/cli/stamp.ts`)

1. Choose `name` and `root` (default `workspaces/<name>/` inside this workspace, or
   an external path the operator names).
2. Copy `templates/` to `<root>/.agent/`, preserving relative layout (prototype
   stamp-out). Create the child root `AGENTS.md` from `templates/AGENTS.md`.
3. Adapt in the child (the only allowed edits):
   - fill `core/agent.md` Environment facts (the ADAPT section),
   - create `profiles/conceptualizer.md` + `profiles/taskmaster.md` (from
     `profiles/TEMPLATE.md` or adapted from the base workspace — the template ships
     TEMPLATE only by design; registry pointers must not dangle after stamp-out),
   - set `registry/agents.json` roles, empty the logs, write child `VERSION` =
     base version + `-child.1` (e.g. `0.1.0-child.1`), write child
     `FRAMEWORK.json` (`applied` = base version, `template.snapshot` copied).
4. Record: append a `work:` entry to base `logs/journal.md`; add the child to base
   CONTEXT.md under "children".
5. Verify the child: files ≤200 lines, CONTEXT.md complete, constitution loads,
   `logs/diff-log.jsonl` exists and is empty, no dangling `../profiles/` pointers.

## Inheritance rules (spec 08)

- Inherited verbatim (never edited by the child): `core/` (constitution, protocol;
  agent.md except the ADAPT section), edit protocol, observation contract, diff-log
  schema, constitution rules 2/3/5/11.
- Adapted (subclass overrides): environment facts, paths, role set (a child may
  start with 1 role), extra rules in a marked `> @override` "Local rules" section.
- Composed modules (opt-in): benchmarks, skills, extra profiles, extra workflows —
  wired by the child's own `config/`.
- Upgrade = re-stamp changed core files via diffs; bump the child VERSION suffix.
  Substitutability: the upgraded child passes the same base checks.

## Deliberately NOT copied

benchmarks (empty), skills (empty), the factory itself (children are not factories
by default — opt-in), workflows beyond `rebuild-file.md`.
