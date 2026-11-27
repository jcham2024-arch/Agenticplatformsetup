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

### Fixed
- Blob/path misassignments in the 7223c9df tree (sha rotation during hand-assembled
  tree JSON) — every path re-bound to its verified blob (07ffd5b9); root files
  (AGENTS.md/CONTEXT.md/HANDOFF.md) restored to correct content.
