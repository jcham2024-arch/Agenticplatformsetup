# CONTEXT.md — authoritative index

"**Not listed here = not authority.**" Index updates land in the same change as the
files they describe (constitution rule 10). Built through P5 (commits 7223c9df,
repaired 07ffd5b9); v2 ingestion (PLAN-2, specs 13–15, scaffolding) 2026-11-27;
P3-mem (memory tiers, ledger, workflows); P2′ (integrator, prompts skeleton); P4′
(cascade router, hydrator, fixtures); P5′ (stdlib wiki, sidecars, compatibility);
P6-alt (bootstrap, rebuild, loop detector, verify, examples, EP conformance) — all
landed 2026-11-27. Remaining: gate RUNS (shell/CI), P6 TS migration, P7 paid side.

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
| registry/ | `agents.json` (61; 4 entries — 3 roles + TEMPLATE, schema_version 1), `models.json` (28; tiers unassigned) |
| profiles/ | `conceptualizer` (35+14 yaml), `taskmaster` (37+19), `integrator` (38+26, WA-APS-001), `TEMPLATE.md` (32), `README.md` (20, ownership table — 3 roles) |
| contracts/ | `edit-protocol.md` (35), `observation.md` (24), `recovery.md` (18), `verification.md` (13), `context-budget.md` (16), `README.md` (12) |
| behaviors/stages/ | `01-navigate.md` (26), `02-plan.md` (23), `03-execute.md` (26), `04-verify.md` (25) |
| behaviors/workflows/ | `new-task.md` (13), `handoff.md` (16), `add-skill.md` (14), `rebuild-file.md` (24), `handling-a-spec-gap.md` (28, invariant 6), `handling-a-loop.md` (33, invariant 7) |
| factories/ | `workspace-factory/README.md` (40, stamp-out), `role-factory/README.md` (24, instantiation) |
| skills/ | `index.md` (22, library index + authoring rules; library starts empty) |
| benchmarks/ | `README.md` (18, metric definitions), `metrics.jsonl` (empty) |
| config/ | `routing.json` (20, rule table + classifier tier, schema_version 2), `.env.example` (8) |
| memory/ (spec 13) | `README.md` (22), `working/README.md`, `episodic/README.md` + genesis + `index.json`, `semantic/README.md` + `L001…L006` |
| ledger/ (spec 13) | `README.md` (event schema), `events.jsonl` (append-only, 5 backfilled entries) |
| prompts/ (P2′, spec 15) | `graph/prompt-graph.json` (schema_version 1, 6 nodes/5 edges), `envelope/README.md` (14), `prefixes/README.md` + 3 role prefixes, `constraints.py` (ConstraintKey registry), `docs-manifest.json` (22 wiki pages) |
| tools/ (P4′–P6-alt, spec 15) | `README.md` (stdlib runtime), `router.py` (cascade), `hydrator.py` (+ `constraints_shim.py`), `build_wiki.py` (wiki + llms.txt, --check), `sidecars.py` (--check), `rebuild.py` (ledger→state + diff-log replay), `loop_detector.py` (4 signals), `verify.py` (acceptance script) |
| `.agent/bootstrap.py` (P6-alt) | drop-in entry: seed validation + wiki build + readiness print |
| root of `.agent/` | `FRAMEWORK.json` (13, template tracking), `README.md` (15), `VERSION` (0.1.0) |

## C. Factory templates (`specs/08-factory.md`)

`factories/workspace-factory/templates/` — 18 files: `AGENTS.md`, `core/` (3),
`profiles/TEMPLATE.md`, `contracts/` (2), `behaviors/stages/` (4),
`behaviors/workflows/rebuild-file.md`, `logs/` (3), `state/snapshots/` + `runs/`
(.gitkeep), `registry/agents.json`. Listed as one unit; stamped children get their
own CONTEXT.md.

## D. Logs (append-only, `specs/07-logging-and-benchmarks.md`)

| Path | State |
|---|---|
| `.agent/logs/diff-log.jsonl` | 12+ entries (sc-*, fx-*, m3-*, p5-*, p6-*) — append-only |
| `.agent/logs/journal.md` | header only — work/error/lesson/decision entries |
| `.agent/logs/ci-runs.md` | header + legend |
| `.agent/logs/INCIDENTS.md` | header + legend |
| `.agent/logs/sessions/2026-11-26-p1-p5-build.md` | P1–P5 build session summary |
| `.agent/logs/builds/` | created at first build/check output |

## E. State + runs + tests + examples

| Path | Purpose |
|---|---|
| `.agent/state/README.md`, `state/snapshots/` | rebuild points, verified against diff-log |
| `.agent/runs/README.md`, `runs/` | per-task `gate.json` / `resume.json` (durable) |
| `tests/fixtures/routing/routing-50.json` | 50 routing queries + expected distribution (AUTHORED-NOT-RUN, gate 11) |
| `tests/extension_points/ep_conformance_test.py` | EP-1…EP-8 conformance suite (spec 14; CI job) |
| `tests/README.md` | fixtures + suites map (gates 11–13, export fixtures) |
| `examples/1-orient-and-plan.md` | cold entry → SCOPE-LOCK → stop (spec 05/01/04) |
| `examples/2-edit-with-journaling.md` | diff/append + diff-log + rebuild drill (spec 02/03/15) |
| `examples/3-loop-caught-and-stopped.md` | loop signals → halt → human fixes spec (spec 15/04, invariant 7) |
| `wiki/` (generated at first bootstrap run — gitignored regenerated state) | index.html + pages + search.json + llms.txt |

## F. Planning + specs (this build)

| File | Purpose |
|---|---|
| [PLAN.md](PLAN.md) | Goal, reviewed systems, research evidence, tree, phases P1–P6, acceptance, OOP model, language policy |
| [PLAN-2.md](PLAN-2.md) | **Revised build plan** (supersedes PLAN §5/§7/§8/§11): WA-APS-001 + WA-COMMERCIAL-001 ingestion, phase order, hard invariants, commercial boundary |
| [specs/README.md](specs/README.md) | Spec index (15 specs) |
| `specs/01…12` | framework, edit-protocol, diff-log+rebuild, roles+protocol, constitution draft, observation+recovery, logging+benchmarks, factory, TS runtime, context routing, documentation, Apex merge |
| `specs/13…15` | memory+ledger (tiered memory, events.jsonl), extension points (EP-1…8, portability), Python stdlib runtime (P6-alt) |
| [instructions/BUILD-STEPS.md](instructions/BUILD-STEPS.md) | Ordered build steps P1–P6 + §v2 remaining phases (P1′→P3-mem→P2′→P4′→P5′→P6-alt→P6→P7) |
| [HANDOFF.md](HANDOFF.md) | State transfer: built changes, what remains, unresolved, next-agent notes |
| `specs/_selfcheck-seed.md` | Edit-protocol dry-run artifact (P5 step 20) |
| [docs/DIAGNOSTIC-P0.md](docs/DIAGNOSTIC-P0.md) | Phase-0 diagnostic: state vs upgrade tree, gaps, drifts fixed |
| [docs/extension-points.md](docs/extension-points.md) | Canonical EP-1…EP-8 reference (open/paid seam) |
| [docs/compatibility.md](docs/compatibility.md) | Framework↔Apex↔GemUi version matrix, 90-day MAJOR policy, release gates (P5′) |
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
