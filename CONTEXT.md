# CONTEXT.md — authoritative index

"**Not listed here = not authority.**" Index updates land in the same change as the
files they describe (constitution rule 10). Built through P5 (commits 7223c9df,
repaired 07ffd5b9); v2 ingestion (PLAN-2, specs 13–15, scaffolding) landed
2026-11-27; P3-mem landed 2026-11-27 (memory tiers, ledger, spec-gap/loop
workflows); P2′→P6-alt pending (shell); **P6 TS runtime COMPLETE 2026-11-30 —
gates 11–15 green, all 8 subcommands live (see §B2)**; **NEXT-001 phases 1–7
COMPLETE 2026-11-30 — MCP server/client, permission presets + executor,
PTC, hooks, replay, Web UI (see §B3)**.

## Feature status (NEXT-001-R1, 2026-11-30)

| Feature | Status |
|---|---|
| Python runtime | Complete |
| TypeScript runtime | Complete |
| MCP server (stdlib) | Complete |
| MCP client (stdlib) | Complete |
| Permission presets + executor | Complete |
| Programmatic Tool Calling | Complete |
| Hooks | Complete |
| Replay | Complete |
| Web UI | Complete |
| Release | v0.4.0 (vendor-agnostic extension namespace; CHANGELOG [Unreleased] → tagged) |

## A. Always loaded (session start, in order)

| File | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | Pointer contract: read order, roles, edit rule |
| `.agent/core/agent.md` | Runtime contract: environment, stage loop, directory map |
| `.agent/core/constitution.md` | 15 hard rules + reading protocol + stop triggers |
| `.agent/profiles/<role>.md` | Assigned role's ownership + behavior |

## B. Framework (`spec: specs/01-framework-spec.md`)

| Area | Files |
|---|---|
| core/ | `agent.md` (74 ln), `constitution.md` (65), `protocol.md` (49) |
| registry/ | `agents.json` (49; schema_version 1), `models.json` (30; tiers deferred (P7), offline-first) |
| profiles/ | `conceptualizer.md` (35), `taskmaster.md` (37), `TEMPLATE.md` (32), `README.md` (17, ownership table) |
| contracts/ | `edit-protocol.md` (35), `observation.md` (24), `recovery.md` (18), `verification.md` (13), `context-budget.md` (16), `README.md` (12, load-on-demand index) |
| behaviors/stages/ | `01-navigate.md` (26), `02-plan.md` (23), `03-execute.md` (26), `04-verify.md` (25) |
| behaviors/workflows/ | `new-task.md` (13), `handoff.md` (16), `add-skill.md` (14), `rebuild-file.md` (24), `handling-a-spec-gap.md` (28, invariant 6), `handling-a-loop.md` (33, invariant 7) |
| factories/ | `workspace-factory/README.md` (40, stamp-out), `role-factory/README.md` (24, instantiation) |
| skills/ | `index.md` (22, library index + authoring rules; library starts empty) |
| benchmarks/ | `README.md` (18, metric definitions), `metrics.jsonl` (empty) |
| config/ | `routing.json` (13, rule table + ceilings, schema_version 1), `.env.example` (8) |
| memory/ (P3-mem, spec 13) | `README.md` (22, tier contract), `working/README.md` (hot tier, <500 tokens), `episodic/README.md` + `2026-11-26-p1-p5-build.md` (genesis summary) + `index.json` (SHA chain, schema_version 1), `semantic/README.md` + `L001…L006-*.md` (6 seeded lessons) |
| ledger/ (P3-mem, spec 13) | `README.md` (event schema), `events.jsonl` (append-only, gapless seq; 5 backfilled entries run-2026-11-26-p1-p5 + the mcp-fix repair event, `meta.backfill: true`) |
| root of `.agent/` | `FRAMEWORK.json` (13, template tracking), `README.md` (15), `VERSION` (0.1.0) |

## B2. TypeScript runtime (`specs/09-ts-runtime-design.md`; P6, 2026-11-29/30)

| Area | Files |
|---|---|
| src/ shared | `shared/types.ts` (contract mirrors: RouteDecision, LedgerEvent, AgentDescriptor, Observation, Loop*), `shared/canonical.ts` (ADR-0004 serializer), `shared/paths.ts` (workspace containment resolver), `shared/float.ts` (pyFloat parity) |
| src/ tools | `router.ts` (cascade + runFixtures), `loop-detector.ts` (4 signals, gate 12), `rebuild.ts` (foldEvents, gate 13), `hydrator.ts` (invariant 3, ceiling, containment), `wiki.ts` (gate 10 determinism, containment), `sidecars.ts` (invariant 8), `bootstrap.ts` (seed validation), `verify.ts` (gates 10–15), `export.ts` (gate 14 round-trip), `examples.ts` (gate 15), `ledger.ts` (append-only writer, lockfile-guarded), `cli.ts` (subcommands, all live) |
| src/ sidecars | one `.md` per module above (invariant 8) |
| tests/ts | 15 suites, 83 tests: canonical, router, loop-detector, rebuild, hydrator, export, examples, wiki, sidecars, bootstrap, verify, paths, mcp-server, mcp-client, ledger |
| tests/fixtures | `routing/` (50 queries + golden), `loops/` (10 sessions), `rebuild/` (5 streams), `export/` (2 frames), `hydrator/` (3 files) |
| examples/ | `01-router-query`, `02-stage-loop`, `03-rebuild` (README + input + expected.json each) |

## B3. Feature layer (NEXT-001-R1; 2026-11-30)

| Area | Files |
|---|---|
| MCP (P1/P2) | `tools/mcp_server.py` (JSON-RPC 2026-07-28 stdio, 4 tools, fault-tolerant), `tools/mcp_client.py` + `tools/mcp_http.py` (initialize-aware stdio+HTTP clients), `tools/mcp_routing.py`, `tools/memory.py` (bounded queries), `tools/wa.py` (`mcp serve|discover|call`), `src/mcp-server.ts` (protocol) + `src/mcp-tools.ts` (tool adapters + caps) + `src/mcp-client.ts` + `src/mcp-cli.ts` (TypeScript twins), `config/mcp.json` |
| Sandbox (P3) | `core/permissions.py` (presets + `resolve_inside` containment + protected machine-managed paths — the enforced boundary), `core/executor.py` (EP-8 ref impl; tool dispatch, read caps), `core/ledger.py` (append-only JSONL journal; lockfile-only lock, seq re-read under the lock — one mechanism for both runtimes), `config/run.json` (preset) |
| PTC (P4) | `tools/agentic_tools.py` (`call()` API, AST import + dynamic-call gate (best-effort), 30s timeout, per-run context in `state/runs/`, journals `loop_signal` after each script), `prompts/prefixes/ptc.md`; router `execution_mode()` (Py+TS); loop_detector `detect_script()` + `persist_signal()` |
| Hooks (P5) | `core/hooks.py` (real Claude Code decision schema), `core/hook_bridge.py` (fires the registry from the executor; journals failures), `config/hooks.json` (ships empty — optional layer over the preset), `hooks/deny_shell.py` example |
| Replay (P6) | `tools/replay.py` (`--step/--json/--expand`) |
| Web UI (P7) | `tools/web.py` (127.0.0.1:3080, http.server only, escaped output) |
| Shared (hardening) | `tools/_import.py` (the one file-path module loader; plain-importable from any tools/ module) |
| Tests | `tools/feature_gates_test.py`, `tools/ptc_hooks_gates_test.py`, `tools/ui_gates_test.py`, `tools/security_gates_test.py`, `tools/mcp_client_gates_test.py`, `tools/hardening_gates_test.py`, `tools/loop_signal_gates_test.py` (gate 16), `tests/ts/mcp-server.test.ts` + `tests/ts/mcp-client.test.ts` + `tests/ts/ledger.test.ts` (MCP/ledger TS parity) |

## C. Factory templates (`specs/08-factory.md`)

`factories/workspace-factory/templates/` — 18 files: `AGENTS.md`, `core/` (3),
`profiles/TEMPLATE.md`, `contracts/` (2), `behaviors/stages/` (4),
`behaviors/workflows/rebuild-file.md`, `logs/` (3), `state/snapshots/` + `runs/`
(.gitkeep), `registry/agents.json`. Listed as one unit; stamped children get their
own CONTEXT.md.

## D. Logs (append-only, `specs/07-logging-and-benchmarks.md`)

| Path | State |
|---|---|
| `.agent/logs/diff-log.jsonl` | 76 entries through `aps-0040` (sc/fx/m3/p6/nx/sec/arc/rp/aps series) — append-only; every mutation journals here |
| `.agent/logs/journal.md` | header only — work/error/lesson/decision entries |
| `.agent/logs/ci-runs.md` | header + legend |
| `.agent/logs/INCIDENTS.md` | header + legend |
| `.agent/logs/sessions/2026-11-26-p1-p5-build.md` | P1–P5 build session summary |
| `.agent/logs/builds/` | created at first build/check output — 2026-11-28 Python gate runs + 2026-11-30 TS runs (ts-test, loop, rebuild, hydrator, verify, export, examples) |
| `.agent/logs/sessions/2026-11-30-p6-completion.md` | P6 TS completion session summary |
| `.agent/logs/sessions/2026-12-01-security-hardening.md` | security hardening pass (containment, run-context isolation, stale golden fix) |

## E. State + runs (regenerable / durable)

| Path | Purpose |
|---|---|
| `.agent/state/README.md`, `state/snapshots/` | rebuild points, verified against diff-log |
| `.agent/runs/README.md`, `runs/` | per-task `gate.json` / `resume.json` (durable) |

## F. Planning + specs (this build)

| File | Purpose |
|---|---|
| [PLAN.md](PLAN.md) | Goal, reviewed systems, research evidence, tree, phases P1–P6, acceptance, OOP model, language policy |
| [PLAN-2.md](PLAN-2.md) | **Revised build plan** (supersedes PLAN §5/§7/§8/§11): WA-APS-001 + WA-COMMERCIAL-001 ingestion, phase order, hard invariants, commercial boundary |
| [specs/README.md](specs/README.md) | Spec index (15 specs) |
| `specs/01…12` | framework, edit-protocol, diff-log+rebuild, roles+protocol, constitution draft, observation+recovery, logging+benchmarks, factory, TS runtime, context routing, documentation, Apex merge |
| `specs/13…15` | memory+ledger (tiered memory, events.jsonl), extension points (EP-1…8, portability), Python stdlib runtime (P6-alt) |
| [instructions/BUILD-STEPS.md](instructions/BUILD-STEPS.md) | Ordered build steps P1–P6 + §v2 remaining phases (P1′→P3-mem→P2′→P4′→P5′→P6-alt→P6→P7) |
| [RUN-PROTOCOL.md](RUN-PROTOCOL.md) | Binding run protocol (WA-PROTOCOL-001); split parts under `docs/run-protocol/` |
| [docs/superpowers/plans/2026-12-02-mcp-hooks-replay-conformance.md](docs/superpowers/plans/2026-12-02-mcp-hooks-replay-conformance.md) | APS-FEATURES-001 conformance plan; split parts under the same directory |
| [HANDOFF.md](HANDOFF.md) | State transfer: built changes, what remains, unresolved, next-agent notes |
| `specs/_selfcheck-seed.md` | Edit-protocol dry-run artifact (P5 step 20) |
| [docs/DIAGNOSTIC-P0.md](docs/DIAGNOSTIC-P0.md) | Phase-0 diagnostic: state vs upgrade tree, gaps, drifts fixed |
| [docs/extension-points.md](docs/extension-points.md) | Canonical EP-1…EP-8 reference (open/paid seam) |
| [docs/adr/README.md](docs/adr/README.md) | ADR index (+ naming-mapping ADR-0002) |

## I. Repo scaffolding

| File | Purpose |
|---|---|
| [LICENSE](LICENSE) | MIT (WA-COMMERCIAL §1.1) |
| [CHANGELOG.md](CHANGELOG.md) | Keep-a-Changelog; semver per PLAN-2 §5 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Boundary rules (paid features → paid repo), edit protocol, CI |
| [.gitignore](.gitignore) | Generated surfaces, scratch, secrets, per-machine layer |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | lint / test / build / verify / no-paid-leakage / extension-points-conformance |

## G. Children

(none yet — stamped children are listed here per `factories/workspace-factory/README.md`.)

## H. Not project content

`.superpowers/sdd/BUILD-STEPS/` — SDD execution scratch (ledger); excluded from the
framework index by design. `.harness/` — app state.
