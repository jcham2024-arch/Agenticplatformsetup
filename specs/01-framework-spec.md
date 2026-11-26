# Spec 01 — `.agent/` framework structure

Defines every directory and file the framework ships with, its purpose, and where the
design came from. Target tree in [PLAN.md §5](../PLAN.md). Rule: a directory exists only
if something real lives in it — no stubs.

## Top-level contract files

| File | Purpose | Source |
|---|---|---|
| `AGENTS.md` (root) | Cross-tool pointer contract: read agent.md, then constitution, then profile. <40 lines. | AGENTS.md standard (agents.md); Alpha root AGENTS.md |
| `.agent/core/agent.md` | Runtime contract: environment facts, stage loop, directory map, live vs deferred commands. | Alpha `.agent/agent.md` (trimmed) |
| `.agent/core/constitution.md` | Hard rules, always loaded, ≤200 lines. | Alpha constitution.md + Apex AGENT_RULES |
| `.agent/core/protocol.md` | conceptualizer ↔ taskmaster message DTOs. | Alpha `.agent/profiles/protocol.md` (promoted into core/ — it is load-bearing) |
| `.agent/README.md`, `VERSION` | Orientation + version. | Both ancestors |
| `.agent/src/` (P6) | TypeScript domain model, repositories, services, CLI. | PoEAA layering (new) |

## Directories

### registry/ — one registry, one ladder
`agents.json`: the only agent registry. Entries use the TS-systems descriptor shape
(id, name, instructions pointer, model tier, tools, disallowedTools, mcp, maxTurns,
memory — [09-ts-runtime-design.md](09-ts-runtime-design.md)). `models.json`: tier ladder
with placeholders; `model` is a tier string resolved through it (provider-agnostic).
*Improvement:* Alpha shipped `agents.json` + `agents-index.json` + `agent-cards.json`
(three overlapping registries) — collapsed to one. Anything that needs an index
generates it from this file; generated files live in `state/`, never in `registry/`.

### profiles/ — role subclasses of core/
`conceptualizer.md` (human-facing: owns all human communication, locks scope, presents
results), `taskmaster.md` (subagent-facing: plans, supervises, integrates; never talks
to the human), `TEMPLATE.md` (for future specialists), `README.md` (ownership table:
every directory and file has one owner; no owner = bug).
*Improvement:* Alpha's 9 profiles → 2 + template, per user decision. Manager/dispatcher
roles fold into taskmaster. Profiles inherit core/ (Layer Supertype) and add only
role-specific behavior.

### contracts/ — segregated interfaces (was rules/)
`edit-protocol.md`, `observation.md`, `recovery.md`, `verification.md`,
`context-budget.md`, `README.md` (which contract loads in which stage). Contracts are
NOT always-loaded; the constitution is. Behaviors depend on these interfaces, never on
concrete tools (dependency inversion). *Source:* agent-harness-construction (observation
+ recovery contracts); Alpha rules/orchestration.md + verification.md (absorbed).

### behaviors/ — application layer (use cases)
`stages/`: `01-navigate.md` (read constitution, profile, journal, index; state what you
know), `02-plan.md` (scope lock, plan, approval gate), `03-execute.md` (diff/append
edits, journal every mutation), `04-verify.md` (run checks, exit codes, log session,
update journal). `workflows/`: `new-task.md`, `handoff.md`, `add-skill.md`,
`rebuild-file.md`. Stages compose contracts on demand (interface segregation).
*Source:* Alpha stages/ + workflows/ (kept, grouped as the application layer).

### factories/ — object factories
`workspace-factory/`: templates + stamp-out procedure for child workspaces (Abstract
Factory + prototype). `role-factory/`: instantiates agent instances from
`registry/agents.json` descriptors. See [08-factory.md](08-factory.md). *Source:* user
decision ("this is the base agent factory"); Alpha factory/ was an empty placeholder.

### skills/ — local library (Python allowed)
`index.md` (single source of truth), authoring rules file. Starts empty of actual
skills. Skill scripts may be Python (user language policy); framework logic is
TypeScript (PLAN §11). *Improvement:* Alpha had `.agent/skills/` + a 35 MB generated `.context/skill-index.json`
that could drift; one index, generated copies forbidden outside `state/`.

### state/ — regenerable
`snapshots/` for rebuild points, generated indexes. Never append-only data. Any build
step may wipe it safely. *Improvement:* Alpha's `.context/` mixed generated artifacts,
human config, and append-only events so `clean-generated` could destroy provenance.

### runs/ — durable run state
Per-task gate/resume files (`gate.json`, `resume.json`). Durable across restarts
(unlike state/), tiny, removed only after FINAL-REPORT. Gate semantics in
[09-ts-runtime-design.md](09-ts-runtime-design.md).

### logs/ — append-only
`diff-log.jsonl`, `sessions/`, `builds/`, `ci-runs.md`, `INCIDENTS.md`, `journal.md`.
Never cleaned by any build step. See [07-logging-and-benchmarks.md](07-logging-and-benchmarks.md).
*Source:* Apex logging convention (user requirement carried over from Apex project).

### benchmarks/ — measurement
`README.md` (definitions) + `metrics.jsonl`. Metrics: task completion rate, retries per
task, pass@1 / pass@3, cost per successful task, plus edit-protocol metrics (apply
success rate, lazy-edit rate). *Source:* agent-harness-construction benchmarking list.

### config/ — composition root + integrations
`routing.json` (rule table + protocol budgets + ceiling, spec 10), `FRAMEWORK.json`
(template version + snapshot hash + skip list, spec 12), `.env.example` (key names
only; real keys in `.agent/.env`, gitignored). MCP server declarations use the
`.mcp.json` pattern when needed. `local/` (gitignored) holds per-machine overrides.

## Dropped from Alpha (with reasons)

- Python tool suite (18 scripts, mcp/server.py, PyPI bootstrap) — offline-hostile; P6
  rebuilds a minimal stdlib set only.
- `.context/`, `.wiki/` generated surfaces — replaced by `state/`.
- 22 profile files, 3,520-skill library — ported only as TEMPLATE + empty index.
- `harness/`, `lifecycle/`, `cost/`, `plugins/` — empty stubs in both ancestors; gone.
- `quarantine/`, `reports/`, `ecosystem/`, `observability/`, `retrieval/`, `security/`,
  `templates/` as separate dirs — no current content; features they stubbed (quarantine
  of risky skills, reports) re-enter only when a real need appears, per lazy-default.

## OOP mapping (PoEAA)

- **Layering**: interface (AGENTS.md, core/agent.md, profiles/) · application workflow
  (behaviors/, factories/) · domain (core/constitution.md, core/protocol.md,
  contracts/, registry/) · data source (logs/, state/). Every layer earns its cost;
  no pass-through layering; lower layers never reach into interface concerns.
- **Inheritance**: core/ is the Layer Supertype — every profile and every child
  workspace inherits it verbatim; profiles subclass it (conceptualizer, taskmaster,
  TEMPLATE as abstract base). Children override only in marked "Local rules" sections
  (open-closed); substitutability = a stamped child passes the same base checks.
- **Composition**: registry, logs, state, skills, benchmarks, config are modules the
  workspace is composed of; config/routing.json is the composition root.
- **Persistence patterns**: logs/diff-log.jsonl is the Unit of Work write-ahead log;
  src/repositories (P6: DiffLogRepository, SnapshotStore) hide JSONL access; message
  types in core/protocol.md are DTOs (transport shapes, not domain models).

## Invariants

1. `logs/` is append-only; nothing in the tree may rewrite or delete it.
2. `registry/` and `skills/index.md` are the single sources; duplicates forbidden.
3. `state/` is disposable; anything that cannot be regenerated must not live there.
4. Every file ≤200 lines; splits carry cross-references (Apex rule).
5. Hierarchy follows the OOP mapping: contracts are interfaces; behaviors never call
   concrete tools directly; core/ is the only inheritance root.
6. Every JSON state/config file carries `schema_version`: additive-only evolution,
   unknown fields ignored, missing required fields are errors, breaking change =
   version bump + a `core/migrations/` step, downgrades refused. Markdown overrides
   use `> @override <reason>` (spec 12 layering).
7. Languages per task (PLAN §11): TypeScript for deterministic logic, markdown for
   contracts (source of truth), JSON for state/config (schema_version'd), Python only
   under skills/. No YAML mirrors — one format per artifact (Alpha's json+yaml sync
   tooling was cut).
