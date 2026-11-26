# Build specs — index

Authoritative index for `specs/`. **Not listed here = not authority.**
Update this file in the same change that adds/removes a spec.

| File | Covers |
|---|---|
| [01-framework-spec.md](01-framework-spec.md) | `.agent/` tree, per-file purpose, kept/dropped/improved vs WorkspaceAlpha |
| [02-edit-protocol.md](02-edit-protocol.md) | Diff/append-only editing: formats, failure modes, recovery |
| [03-diff-log-and-rebuild.md](03-diff-log-and-rebuild.md) | `diff-log.jsonl` schema, WAL ordering, snapshot + replay rebuild |
| [04-roles-and-protocol.md](04-roles-and-protocol.md) | conceptualizer/taskmaster roles, message contract, gates |
| [05-constitution-draft.md](05-constitution-draft.md) | Hard-rules draft for `.agent/constitution.md` |
| [06-observation-and-recovery.md](06-observation-and-recovery.md) | Tool observation contract, error recovery contract |
| [07-logging-and-benchmarks.md](07-logging-and-benchmarks.md) | logs/ discipline, benchmark metrics and definitions |
| [08-factory.md](08-factory.md) | Base agent factory: templates, child stamp-out procedure |
| [09-ts-runtime-design.md](09-ts-runtime-design.md) | P6 TS core: descriptors, tools, gates, durable steps, guardrails, hooks (research pass 2) |
| [10-context-routing.md](10-context-routing.md) | DAG router: rule table, protocol budgets, generated graph, token ceilings (pass 3) |
| [11-documentation-system.md](11-documentation-system.md) | Sidecar docs, lean code, manifest-driven wiki + llms.txt (pass 3) |
| [12-apex-merge.md](12-apex-merge.md) | Framework = default state; override layering, FRAMEWORK.json, Apex instantiation (pass 3) |

Related outside `specs/`: [PLAN.md](../PLAN.md) (plan, phases, acceptance),
[instructions/BUILD-STEPS.md](../instructions/BUILD-STEPS.md) (ordered build steps).
