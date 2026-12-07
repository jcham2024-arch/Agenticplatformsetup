# PLAN-2 — revised build plan (WA-APS-001 + WA-COMMERCIAL-001 ingestion)

> Document ID: APS-PLAN-002. Supersedes `PLAN.md` §5 (tree), §7 (phases), §8
> (acceptance), §11 (language policy). `PLAN.md` §10 (OOP model) stays in force.
> Dependencies: `AGENTICPLATFORMSETUP-UPGRADE.md`, `COMMERCIAL-ARCHITECTURE.md`,
> `docs/DIAGNOSTIC-P0.md`.

## 1. Goal state (from the two instruction docs)

A portable `.agent/` seed that drops into any workspace and runs a deterministic,
auditable, spec-driven agentic environment — **MIT-licensed, complete, standalone**
(WA-COMMERCIAL §0). Three runtimes share one contract: Python stdlib (P6-alt, runs
today under the harness), TypeScript (P6, when shell+node exist), Java/Apex (paid,
instantiates the seed). A session created in one runtime is readable by the others.

## 2. Target tree v2 (Option A — mapped, no renames)

Adopts WA-APS-001 §3.2 onto the built OOP hierarchy. Additions marked **+**;
mappings recorded in `docs/adr/0002-*`:

```
.agent/                       # built through P5 (80 files on main @ 07ffd5b9)
├── core/                     # Layer Supertype (unchanged; constitution gains invariants §4)
├── registry/                 # agents.json + models.json (gains integrator entry, P2′)
├── profiles/                 # conceptualizer / taskmaster / integrator (+ .yaml pairs, P2′)
├── contracts/                # ≡ upgrade-doc rules/ (ADR-0002); gains spec-gap + loop contracts
├── behaviors/                # ≡ upgrade-doc root stages/ + workflows/ (ADR-0002)
│   ├── stages/               # 01–04 (integrator owns 04)
│   └── workflows/            # + handling-a-spec-gap.md, handling-a-loop.md
├── factories/                # workspace-factory + role-factory (templates gain integrator)
├── skills/                   # index.md + authoring rules (starts empty — settled, §7)
├── state/                    # ≡ upgrade-doc context/ (ADR-0002): graph, manifest, shards (P4′)
├── runs/                     # gate.json / resume.json (unchanged)
├── logs/                     # append-only: diff-log.jsonl, journal, sessions, ci-runs, INCIDENTS
├── benchmarks/               # + routing fixtures results, loop-detector precision
├── config/                   # routing.json (gains classifier tier, P4′), FRAMEWORK.json
├── memory/                   # + working/ episodic/ semantic/ (P3-mem, spec 13)
├── ledger/                   # + events.jsonl append-only event stream (P3-mem, spec 13)
├── prompts/                  # + graph/, envelope/, prefixes/, constraints registry (P2′)
├── tools/                    # + stdlib runtime: bootstrap, router, rebuild, loop_detector,
│                             #   build_wiki, sidecars, verify (P5′/P6-alt, spec 15)
├── tests/                    # + fixtures: 50 routing, 10 loop sessions, 5 rebuild (P4′+)
└── bootstrap.py              # + drop-in entry (P6-alt)
repo root: docs/{extension-points,compatibility,DIAGNOSTIC-P0}.md, docs/adr/,
LICENSE, CHANGELOG.md, CONTRIBUTING.md, .gitignore, .github/workflows/ci.yml,
examples/ (3 worked examples, P6-alt)
```

## 3. Phase order (supersedes PLAN.md §7) — each gate blocks the next

| Phase | Deliverable | Gate (authored now, executed when shell/CI exists) |
|---|---|---|
| P1′ | seed contract updates + `docs/extension-points.md` + LICENSE + CHANGELOG + CONTRIBUTING + .gitignore + `docs/adr/0001` + CI workflow | CI jobs defined: lint (markdown+JSON schema), test, build, verify, `no-paid-leakage`, `extension-points-conformance` |
| P3-mem | `memory/` 3 tiers + `ledger/events.jsonl` + spec-gap event | `rebuild.py` produces byte-identical state on 5 fixtures (spec 13) |
| P2′ | integrator role (+.yaml pairs), loop + spec-gap contracts, prompts/ skeleton | profiles/ = 3 roles × (.md+.yaml) + TEMPLATE; no role owns >40% of engine areas |
| P4′ | cascade router: rules → keyword classifier → FUZZY (<0.6) + hydrator | 50 routing fixtures: rules ≥60%, classifier ≥30%, FUZZY <10%; every FUZZY logged |
| P5′ | `tools/build_wiki.py` + `sidecars.py` + `docs/compatibility.md` + CONTEXT/HANDOFF refresh | `build_wiki.py --check` exits 0, identical output ×2; CONTEXT lists every file |
| P6-alt | bootstrap + executor + verifier + loop_detector + rebuild + export path | 10 fixture sessions; loop precision ≥0.8; upgrade+downgrade fixtures pass (WA-COMMERCIAL §5.3) |
| P6 | TypeScript runtime migration | byte-identical to P6-alt on all fixtures |
| P7 | Apex instantiation (paid side) | out of scope here — recorded in compatibility.md |

P1–P5 (executed, commit `07ffd5b9`) are accepted as the base; P1′–P5′ revise/extend
them in place via the edit protocol (diffs/appends).

## 4. Hard invariants (WA-APS-001 §3.4, enforced by constitution rev + verifier)

1. No suppression (`# noqa`, `# type: ignore`, skipped checks, threshold lowering).
2. No fabricated tool results — every `tool_result` has a real exit code/output.
3. No routing without a typed `RouteDecision`; prose routing is a bug.
4. No prose handoffs between agents — agent-facing messages are typed JSON.
5. No state without a ledger event — if it is not in `events.jsonl`, it did not happen.
6. No spec gap without a stop — ambiguity ⇒ `spec_gap` event + stop, never a guess.
7. No loop without detection — the detector runs every turn; `halt` stops the session.
8. No sidecar drift — `sidecars.py --check` in CI; every >40-line source has a sidecar.

## 5. Commercial boundary (WA-COMMERCIAL, enforced in this repo)

- This repo is 100% MIT, stdlib-only (Python 3.11+), offline, zero paid deps.
- Extension points EP-1…EP-8 ship here as: interface + wire JSON schema + reference
  implementation (open source) + stub + conformance test (`docs/extension-points.md`,
  spec 14).
- Paid may not: modify core, fork, require network from open source, require a
  provider, put paid data in the open ledger schema (namespaced
  `ext.<vendor>.<event>` only, preserved-then-ignored; the vendor segment is
  the emitting product's choice).
- Open source may not: ship license flags, degrade without paid, depend on paid libs.
- Data portability: sessions JSONL, ledger JSONL append-only, memory markdown+YAML,
  wiki static HTML (JS optional), `wa export --format=open-source` lossless —
  upgrade/downgrade fixtures are release gates.

## 6. Acceptance additions (supersedes PLAN.md §8; items 1–9 carry over)

10. `python .agent/bootstrap.py` runs from a clean copy and validates the seed.
11. 50 routing fixtures pass the cascade distribution gate (P4′).
12. Loop detector precision ≥ 0.8 on 10 fixture sessions (P6-alt).
13. `rebuild.py --from-events` restores byte-identical state from 5 fixtures (P3-mem+).
14. `docs/compatibility.md` exists at v1.0 and states framework↔Apex↔GemUi versions.
15. `no-paid-leakage` grep is clean: no `enterprise|license|apex|gemui` code branches
    in `.agent/ tools/` (doc references only).

## 7. Settled decisions (close PLAN.md §9 open questions)

- **Skill library starts empty** (Flaw 7): auditable-by-construction; users build or
  import via the skill-rewrite process. Rationale recorded in README + skills/index.
- **Model tiers stay placeholders** until P6-alt runtime work needs them.
- **Child naming**: `workspaces/<name>/` default, stamp-out per spec 08.
- **GemUi** (Flaw 6): out of scope for this repo. The framework produces the consumer
  surface (wiki, `llms.txt`, session/ledger records) that GemUi reads; the consumer
  contract lives in `docs/extension-points.md` EP-5/EP-6. No GemUi work in any phase.

## 8. Language policy v2 (supersedes PLAN.md §11)

- **Now (no shell):** markdown contracts, JSON state/config, YAML profile front
  matter. All Python/TS code is authored in P5′/P6-alt and executes when shell/CI is
  available (gates authored, marked deferred — per `.agent/contracts/verification.md`).
- **P6-alt (default runtime):** Python 3.11+ stdlib only. `tools/` + `bootstrap.py`.
- **P6 (migration):** TypeScript, byte-identical to P6-alt on all fixtures; only when
  node/tsc verified on device.
- **Skills:** Python scripts under `skills/` allowed (unchanged).
