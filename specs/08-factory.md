# Spec 08 — Base agent factory

This workspace is the **base agent factory**: `.agent/` is the source of truth, and
`factories/` stamps out child agent workspaces. Alpha's `factory/` was an empty
placeholder; here the function is explicit. Two factories: `workspace-factory/`
(child workspaces — Abstract Factory + prototype stamp-out) and `role-factory/`
(agent instances instantiated from `registry/agents.json` descriptors).

## What a child workspace gets

`factories/workspace-factory/templates/` contains the minimal skeleton a child needs to
run:

```
factories/workspace-factory/templates/
├── AGENTS.md                  # pointer contract (root, <40 lines)
├── core/                      # Layer Supertype: agent.md, constitution.md, protocol.md
├── profiles/TEMPLATE.md       # role template (subclasses core/)
├── contracts/                 # edit-protocol + observation (non-negotiable, copied verbatim)
├── behaviors/                 # 4 stage files + rebuild-file workflow
├── logs/                      # skeleton: empty diff-log.jsonl, journal.md, sessions/
├── state/snapshots/           # empty, regenerable
├── runs/                      # empty; gate.json/resume.json land here per task
└── registry/agents.json       # child's own registry (starts with the 2 roles)
```

Deliberately NOT copied: benchmarks (empty), skills (empty), factory/ itself (children
are not factories by default — opt-in flag), workflows beyond `rebuild-file.md`.

## Stamp-out procedure (manual until P6 script)

1. Choose `name` and `root` (default `workspaces/<name>/` inside this workspace, or an
   external path if the user says so).
2. Copy the template tree to `<root>`, preserving relative layout (prototype stamp-out).
3. In the child: fill `agent.md` environment facts (workspace path, harness, roles),
   rename placeholders in AGENTS.md, set `registry/agents.json` roles, empty the
   logs, write `VERSION` = base version + `-child.1`.
4. Record the stamp-out: append to base `logs/journal.md` (`work:` entry) and add the
   child to base CONTEXT.md under "children".
5. Verify: child passes the same checks — files ≤200 lines, CONTEXT.md complete,
   constitution loads, diff-log exists and is empty.

## Inheritance rules

- **Inherited verbatim (Layer Supertype)**: core/ (agent.md, constitution.md,
  protocol.md), edit protocol, observation/recovery contract, diff-log schema,
  constitution rules 2/3/5/11 (edits journaled, no silent failure, honest reporting,
  append-only logs). The child never modifies these — inheritance, not copying.
- **Adapted (subclass overrides)**: environment facts, paths, role set (a child may
  start with 1 role). Overrides live in a marked "Local rules" section; the supertype
  stays untouched (open-closed).
- **Composed modules**: benchmarks, skills, extra profiles from TEMPLATE, extra
  workflows — the child's composition root (its config/) wires what it uses.
- **Upgrade = re-stamp changed core files via diffs** (edit protocol), bump the
  VERSION suffix. Substitutability check: the upgraded child passes the base checks.

## Versioning

Base `.agent/VERSION` is semver-ish. Children record the base version they were
stamped from in their `VERSION` suffix (`-child.1`), so drift is visible. Upgrading a
child = re-copy changed core files via diffs + bump the suffix.

## Why this shape

The factory keeps the core small and forced through one path: everything a child
inherits is a file, everything a file is, is in CONTEXT.md, and everything non-core is
explicitly adapted or local. That makes "what does my child agent get?" answerable by
listing one directory.
