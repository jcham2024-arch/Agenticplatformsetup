# Build instructions — `.agent/` base agent factory

Ordered steps. Each step names files to create, what they must contain, and how to
verify. Work top-to-bottom; do not skip ahead. Files ≤200 lines; split with named
parts and cross-references if longer.

## Phase P1 — core contract

1. `AGENTS.md` (root, <40 lines). Pointer contract: read `.agent/agent.md` first; then
   `.agent/constitution.md`; then the assigned profile. State the two roles and the
   edit rule in one sentence each. Verify: any agent reading only this file knows where
   everything lives.
2. `.agent/core/agent.md`. Runtime contract, adapted from WorkspaceAlpha's: environment
   facts (AndroidHarness, app UID, no root, stdlib-only), stage loop (navigate → plan →
   execute → verify), where every directory lives, commands that exist today (file
   tools only) and commands deferred to P6. Verify: every path it references exists.
3. `.agent/core/constitution.md`. Finalize from `specs/05-constitution-draft.md`.
   ≤200 lines, always-loaded. Verify: no rule contradicts another file; count lines.
4. `.agent/core/protocol.md`. Message DTOs from `specs/04-roles-and-protocol.md` §3.
5. `.agent/README.md` + `.agent/VERSION` (0.1.0).

Acceptance for P1: a fresh agent can orient using only these five files.

## Phase P2 — structure

6. `.agent/registry/agents.json`: one registry, two roles + TEMPLATE entry. Fields per
   the spec 09 descriptor: `id`, `name`, `instructions`, `model`, `tools`,
   `disallowedTools`, `mcp`, `maxTurns`, `memory`. No second index anywhere.
7. `.agent/registry/models.json`: 3-tier ladder shape, placeholder entries marked
   `"status": "unassigned"` until user picks models.
8. `.agent/profiles/conceptualizer.md`, `taskmaster.md`, `TEMPLATE.md`, `README.md`
   (ownership table). Content per `specs/04-roles-and-protocol.md`.
9. `.agent/contracts/`: `edit-protocol.md`, `observation.md`, `recovery.md`,
   `verification.md`, `context-budget.md` + `README.md` (load-on-demand index).
   Content per specs 02, 06 and Apex verification protocol.
10. `.agent/behaviors/stages/`: `01-navigate.md` .. `04-verify.md`. Each: goal, inputs,
    outputs, exit criteria, which contracts load in that stage (compact at stage
    boundaries).

Acceptance for P2: registry parses as JSON; profiles reference only existing rules.

## Phase P3 — state + logs

11. `.agent/logs/`: empty `sessions/`, `builds/`, `ci-runs.md` (header + column legend),
    `INCIDENTS.md` (header + format legend), `journal.md` (empty), `diff-log.jsonl`
    (empty, 0 bytes is valid).
12. `.agent/state/snapshots/.gitkeep` + a `README.md` explaining snapshots are
    regenerable and never hand-edited; plus `.agent/runs/README.md` (gate.json /
    resume.json per task-id, cleaned after FINAL-REPORT — spec 09).
13. `.agent/benchmarks/README.md` (metric definitions from `specs/07`) +
    `metrics.jsonl` (empty).
14. `.agent/config/routing.json` (rule table + protocol budgets per spec 10) +
    `.agent/FRAMEWORK.json` (spec 12 skeleton) + `.agent/.env.example`
    (key names only, no values).

Acceptance for P3: `diff-log.jsonl` schema documented in logs README matches
`specs/03-diff-log-and-rebuild.md` exactly.

## Phase P4 — factory

15. `.agent/factories/workspace-factory/templates/`: minimal child skeleton per
    `specs/08-factory.md` (AGENTS.md, core/, contracts/, behaviors/, logs skeleton,
    diff-log.jsonl empty, profiles/TEMPLATE.md).
16. `.agent/factories/workspace-factory/README.md`: stamp-out procedure per
    `specs/08-factory.md` (manual for now; script deferred to P6).
17. `.agent/factories/role-factory/README.md`: how agent instances are instantiated
    from `registry/agents.json` (descriptors: role, stage, model_tier, skills, tools).

Acceptance for P4: the template list in workspace-factory/README.md matches the directory exactly.

## Phase P5 — verification pass

18. Line-count check: every file ≤200 lines; record counts in CONTEXT.md.
19. `CONTEXT.md` (root): index every file in the workspace using the Apex §2 pattern
    (always-loaded / on-demand / logs / state). "Not listed = not authority."
20. Edit-protocol dry run: create `specs/_selfcheck-seed.md`, modify it via diff,
    append a line, then rebuild the original from the diff-log entries; verify SHA-256
    match. Record the run in `.agent/logs/sessions/`.
21. `HANDOFF.md` (root): state transfer doc — what exists, what is deferred, next steps.

## Phase P6 — deferred (needs shell execution)

22. `git init` + `.gitignore` (`.env`, `node_modules/`, `dist/`, `__pycache__/`).
23. Verify node + tsc/tsx on device (PLAN §11 gate); if absent, stop and ask — no
    silent fallback.
24. TypeScript `src/` per specs 01 + 09: `domain/` (DiffLogEntry, Role, Workspace,
    message DTOs), `repositories/` (DiffLogRepository, SnapshotStore — the only code
    touching logs/ and state/), `services/` (SessionService = Unit of Work commit,
    StampOutService, RebuildService, HookRegistry, GateWatcher, ContextRouter,
    WikiBuilder, FrameworkSync), `cli/` (journal.ts, rebuild.ts, check-lines.ts,
    stamp.ts, build-graph.ts, build-wiki.ts, framework-sync.ts — thin entry points,
    no domain logic).
25. Python scripts allowed only under `skills/`.
26. Hook enforcement of the edit protocol where the harness supports hooks.
27. Self-checks: FUZZY fallback (known query → expected file), schema_version
    validation on load, wiki + llms.txt regeneration from the docs manifest,
    sidecar-presence check (src file >~40 lines ⇒ sidecar exists).

## Global rules for the builder

- Build with file tools only; no network, no pip, no shell until P6.
- Every file created gets a CONTEXT.md entry in the same change.
- Existing-file changes during the build itself follow `specs/02-edit-protocol.md`
  (diff or append), so the builder obeys its own rule from the first edit.
