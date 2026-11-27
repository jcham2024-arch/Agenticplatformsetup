# .agent/ — base agent factory

Runtime for this workspace and the factory that stamps out child agent workspaces
(`factories/workspace-factory/`).

Start: `core/agent.md` → `core/constitution.md` → `profiles/<role>.md` →
`behaviors/workflows/` runbook for the task.

- Index: `../CONTEXT.md` — "not listed = not authority."
- Framework is the default, project-agnostic state; projects instantiate it and
  override via the layering in `../specs/12-apex-merge.md`.
- State: built through P5 (structure, state, logs, factory, verification). P6
  (TypeScript `src/`, git, hooks, wiki generator) is deferred until shell + node
  are verified on device.
- Version: see `VERSION`.
