# PLAN — Base Agent Factory (`.agent/`)

Status: P1–P5 built (main @ 07ffd5b9); superseded by [PLAN-2.md](PLAN-2.md) for tree/phases/acceptance/language — WA-APS-001 + WA-COMMERCIAL-001 ingested (2026-11-27).

## 1. Goal

Build a `.agent/` folder in this workspace (`/storage/emulated/0/AGENT`) that contains
everything needed to run an agentic workspace, and acts as the **base agent factory**:
the source of truth from which child agent workspaces are generated.

## 2. What we reviewed

- **WorkspaceAlpha** `.agent/` (primary base): constitution (10 hard rules), agent.md
  runtime contract (AndroidHarness-aware), conceptualizer/taskmaster role split with
  typed message protocol, 4-stage loop (navigate → plan → execute → verify), 22 profile
  files, 18 Python tools, rules/, workflows/, registry JSONs, skills library.
- **Consolidation-** `.agent/`: the ancestor seed (v0.1.0). Confirms which parts of Alpha
  are additions (logs/, rules/, stages/, workflows/, secrets/, constitution.md) and which
  are stubs in both (harness/, lifecycle/, cost/, plugins/).
- **ApexAgentManagementChat**: governance patterns — always-loaded rule contract with
  hard prohibitions treated as build failures, 200-line file cap with named split parts,
  CONTEXT.md as authoritative file index ("not listed = not authority"), append-only
  logs (ci-runs.md, INCIDENTS.md, sessions/), HANDOFF.md state transfer, verification
  protocol (exact exit codes, never claim pass from memory).

## 3. What external research says (evidence)

- **Edit protocols**: Aider benchmarks — unified diff cut lazy edits 3x vs search/replace
  on one model family, but search/replace wins on larger models; flexible hunk application
  reduces edit errors 9x. OpenHands moved to `str_replace_editor` (unique-anchor
  replace + `undo_edit`). SWE-agent: range-edit + lint guardrail + immediate feedback =
  18.0% vs 10.3% (no edit tool) on SWE-bench Lite. Whole-file rewrite is only cheap for
  small files (<~300 tokens) and risks truncation corruption.
- **Workspace conventions**: AGENTS.md is the cross-tool standard (no required fields,
  nearest-file-wins); Claude Code adds `.claude/` (skills, hooks, rules) where **hooks are
  the enforcement layer** — markdown rules alone are advisory; MCP servers are declared
  per workspace (`.mcp.json` pattern); strong orchestrator-worker systems add scope lock,
  approval gates, and escalation on top of a minimal role split.
- **Rebuildable state**: git is the baseline reconstruction mechanism; agents add an
  append-only event log (OpenHands EventStream: typed events replayed left-to-right).
  Raw unified diff + SHA-256 before/after per entry is enough for code; JSON Patch
  (RFC 6902) only for structured JSON state. Rebuild = snapshot + replay in sequence
  order with hash verification; hash mismatch = corruption, stop and report, never skip.
  Checkpoint systems that store opaque snapshots were rejected (not diffable, not portable).
- **TS agent systems (research pass 2)**: Mastra/VoltAgent (declarative agent
  descriptors, Zod tools, evals), Vercel AI SDK (stop conditions, per-step gates),
  OpenAI Agents SDK (typed handoffs, guardrails, idempotent history), Inngest AgentKit
  (durable steps, human-approval events), LangGraph.js (interrupt + resume gates,
  checkpoint metadata), Claude Agent SDK (hook taxonomy, permission order, subagent
  isolation, compaction at boundaries). Full mapping: specs/09 — everything collapses
  into files + a small TS core; no external runtime.
- **Pass 3 (router/docs/layering)**: drop VECTOR offline (no embeddings runtime;
  just-in-time retrieval beats precomputed indexes for code agents) → deterministic
  FUZZY fallback; cut the cognitive-modes config; sidecar convention needs an
  enforcement check (no public precedent found); manifest-driven wiki + llms.txt /
  llms-full.txt (llmstxt.org) as agent-facing index; 6-layer override cascade
  (managed → session → local → project → user → core) with @override marking;
  FRAMEWORK.json snapshot-hash template tracking (cruft model, offline); schema_version
  additive-only policy on every JSON state/config file.

## 4. User scope decisions

1. **All edits to existing files happen only as diffs or appends.** No full-file rewrite
   of an existing file (exception: new files, and files under ~300 tokens).
2. **Rebuild a file to any state.** Every mutation is journaled; snapshot + replay
   reconstructs any historical state.
3. **Lean diff log**: one append-only `diff-log.jsonl` with a small schema (id, ts, agent,
   session, seq, path, op, before_sha, after_sha, diff, parent, meta).
4. **Minimal role set**: conceptualizer + taskmaster (+ TEMPLATE). Specialists added later,
   never pre-built.
5. This workspace is the **base agent factory**: it must be able to stamp out child
   workspaces from its own templates.

## 5. Target structure

```
AGENT/
├── AGENTS.md                  # pointer contract (any tool's entrypoint, <40 lines)
├── CONTEXT.md                 # authoritative index; "not listed = not authority"
├── HANDOFF.md                 # state transfer between sessions (Apex format)
├── PLAN.md                    # this plan
├── specs/                     # build specs (this pass)
├── instructions/              # build instructions (this pass)
├── wiki/                      # generated human-facing HTML + llms.txt (spec 11)
└── .agent/                    # the framework (built after plan approval)
    ├── core/                  # Layer Supertype: inherited by every profile and child
    │   ├── agent.md           # runtime contract, environment facts, stage loop
    │   ├── constitution.md    # hard rules, always loaded, <=200 lines
    │   ├── protocol.md        # message DTOs: SCOPE-LOCK ... FINAL-REPORT
    │   └── README.md + VERSION
    ├── registry/              # Registry pattern: well-known descriptors
    │   ├── agents.json        # ONE registry (role, stage, model_tier, skills, tools)
    │   └── models.json        # model tier ladder
    ├── profiles/              # subclasses of core/ (inheritance)
    │   └── conceptualizer.md, taskmaster.md, TEMPLATE.md, README.md
    ├── contracts/             # segregated interfaces (was rules/)
    │   ├── edit-protocol.md, observation.md, recovery.md, verification.md,
    │   └── context-budget.md, README.md
    ├── behaviors/             # application layer: use cases
    │   ├── stages/            # 01-navigate .. 04-verify (one file per stage)
    │   └── workflows/         # runbooks: new-task, handoff, add-skill, rebuild-file
    ├── factories/             # object factories (creation)
    │   ├── workspace-factory/ # stamps child workspaces from templates/
    │   └── role-factory/      # instantiates agent instances from registry/
    ├── src/                   # TypeScript domain model + adapters (P6)
    │   └── domain/, repositories/, services/, cli/
    ├── skills/                # local skill library + index.md; Python allowed here
    ├── state/                 # snapshots/ (data source, regenerable)
    ├── runs/                   # durable per-task run state: gate.json, resume.json
    ├── logs/                  # data source, append-only: diff-log.jsonl, sessions/,
    │                          # builds/, ci-runs.md, INCIDENTS.md, journal.md
    ├── benchmarks/            # metrics.jsonl + README (definitions)
    ├── config/                # composition root: routing.json, FRAMEWORK.json
    ├── local/                 # gitignored per-machine overrides (spec 12 layering)
    └── .env.example           # secrets template; .env gitignored
```

## 6. Improvements over WorkspaceAlpha

1. **Offline-first**: no PyPI bootstrap, no pip. Pure markdown/JSON; scripts are stdlib-only
   and deferred until shell execution is available.
2. **One registry, one skill index, one status doc** — Alpha had three overlapping agent
   registries and two skill indexes that could drift.
3. **Diff/append-only editing + diff log + rebuild** (new capability, user scope).
4. **Observation contract + error recovery contract as first-class rules** (from
   agent-harness-construction): every tool result reports status/summary/next_actions/
   artifacts; every error path carries root-cause hint, safe retry, stop condition.
5. **Generated vs append-only separation**: `state/` regenerable, `logs/` never cleaned by
   any build step (Alpha mixed both in `.context/`).
6. **No stub directories**; every dir has a populated purpose or does not exist.
7. **200-line cap enforced on framework files**, split parts cross-referenced (Apex rule).
8. **Factory function explicit** (`factories/`), not implied.
9. **Hooks gap stated honestly**: markdown rules are advisory; enforcement contract is
   defined in contracts/edit-protocol.md for a later hook/script phase (needs shell).

## 7. Build phases (post-approval)

- **P1 core contract**: AGENTS.md, core/ (agent.md, constitution.md, protocol.md).
- **P2 structure**: registry/, profiles/ (2 roles + TEMPLATE), contracts/ (5), behaviors/stages/ (4).
- **P3 state + logs**: logs/ skeleton, diff-log schema file, benchmarks/, config/.
- **P4 factories**: factories/ templates + stamp-out procedure doc.
- **P5 verification pass**: line counts <=200, CONTEXT.md lists every file, edit-protocol
  dry run on one seeded file, rebuild dry run from diff log. Then HANDOFF.md.
- **P6 (deferred, needs shell)**: git init; verify node + tsc/tsx on device; build
  TypeScript `src/` (domain, repositories, services, cli) per specs 01 + 09; validators,
  journal, rebuild, stamp-out commands; hook registry + gate watcher; skills may ship
  Python scripts.

## 8. Acceptance criteria

1. Every file <=200 lines; splits carry cross-references.
2. CONTEXT.md indexes every file; nothing exists outside the index.
3. Edit protocol dry run: seed file → modify via diff → append → rebuild original from
   log → hashes match.
4. Rebuild procedure documented such that any agent can execute it without asking.
5. Factory dry run: stamps a child workspace skeleton from templates with 0 manual edits.
6. No PyPI/pip/network anywhere in the documented build path.
7. Hierarchy follows the OOP model (§10): core inherited by profiles and children;
   a stamped child passes the same base checks (substitutability); modules wired via
   config/ as composition root.
8. Gate round-trip documented and dry-run: gate.json → resume.json with a typed resume
   value; stage replay skips completed steps (spec 09).
9. Every JSON state/config file carries `schema_version` (additive-only, spec 01
   invariant 6); FUZZY fallback has a self-check; wiki + llms.txt regenerate from one
   docs manifest.

## 9. Open questions

- Skill library: port anything from Alpha's 3,520-skill library now, or start empty with
  index.md + authoring rules only? (Recommended: start empty.)
- Model tiers: keep Alpha's 3-tier ladder shape in registry/models.json with placeholder
  entries, or defer until models are chosen?
- Child workspace naming scheme for factories/ output (e.g., `workspaces/<name>/`)?

## 10. OOP and layering model (PoEAA)

Full mapping in [specs/01 §OOP mapping](specs/01-framework-spec.md). Summary:

- **Layers**: interface (AGENTS.md, core/agent.md, profiles/) · application workflow
  (behaviors/, factories/) · domain (core/constitution.md, core/protocol.md,
  contracts/, registry/) · data source (logs/, state/). No layer reaches past its
  boundary; no pass-through layering.
- **Inheritance**: core/ = Layer Supertype, inherited verbatim by every profile and
  child workspace. profiles/ subclass core/; TEMPLATE.md is the abstract base for
  future specialists. Children override only in marked local sections (open-closed).
- **Composition**: a workspace is composed of modules (registry, logs, state, skills,
  benchmarks); config/routing.json is the composition root. behaviors/ depend on
  contracts/ interfaces, never on concrete tools (dependency inversion, interface
  segregation: stages load only the contracts they need).
- **Factories**: factories/workspace-factory/ (Abstract Factory + prototype stamp-out,
  spec 08); factories/role-factory/ instantiates agents from registry/agents.json
  (Registry pattern). src/ (P6) adds DiffLogRepository, SnapshotStore, SessionService
  (Unit of Work), StampOutService — persistence hidden behind repositories.

## 11. Language policy

- Logic and scripting: TypeScript (`src/`, validators, journal, rebuild, stamp-out).
- Skills: Python scripts allowed under `skills/`.
- Everything else: markdown + JSON.
- P6 gate: verify node + tsc/tsx on device before `src/`; if absent, stop and ask (constitution).
