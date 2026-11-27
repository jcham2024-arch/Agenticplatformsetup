# Changelog

All notable changes to `Agenticplatformsetup`. Format: Keep a Changelog; semver
per PLAN-2 §5 (MAJOR breaks session/ledger/RouteDecision/EP schemas; MINOR adds
EPs/fields/profiles; PATCH otherwise).

## [Unreleased]

### Added (2026-11-27)
- `.agent/` framework built through P5: core contract (constitution, protocol,
  runtime contract), registry, profiles, contracts, stages + workflows, factories
  (workspace + role) with 18-file template tree, skills index, benchmarks, config,
  logs (diff-log WAL), state, runs. (commits 7223c9df, repaired 07ffd5b9)
- Ingested `AGENTICPLATFORMSETUP-UPGRADE.md` + `COMMERCIAL-ARCHITECTURE.md`:
  PLAN-2.md (revised phases 0→P1′→P3-mem→P2′→P4′→P5′→P6-alt→P6→P7), specs 13–15
  (memory+ledger, extension points, stdlib runtime), spec revisions (integrator
  role, runtime invariants, cascade classifier tier, stdlib wiki, EP boundary),
  BUILD-STEPS v2, docs/extension-points.md, CI workflow, LICENSE/CHANGELOG/
  CONTRIBUTING/.gitignore, docs/adr/0001, docs/DIAGNOSTIC-P0.md.
- P3-mem: memory/ 3 tiers (6 lessons seeded, episodic SHA chain), ledger/
  events.jsonl (backfilled), spec-gap + loop workflows. (21ca89e)
- P2′: integrator role (.md+.yaml + companions), registry 4 entries, prompts/
  skeleton (graph, envelope, prefixes, constraints.py). (09a752e)
- P4′: tools/router.py (3-tier cascade, typed RouteDecision, 0 LLM),
  tools/hydrator.py (ceiling enforcement), routing.json schema v2 (classifier),
  50-query routing fixture. (09a752e)
- P5′: tools/build_wiki.py (manifest-driven HTML wiki + llms.txt/llms-full.txt,
  determinism --check), tools/sidecars.py (--check gate), docs/compatibility.md
  (framework↔Apex↔GemUi matrix), docs manifest (22 pages).

### Fixed
- Blob/path misassignments in the 7223c9df tree (sha rotation during hand-assembled
  tree JSON) — every path re-bound to its verified blob (07ffd5b9); root files
  (AGENTS.md/CONTEXT.md/HANDOFF.md) restored to correct content.
