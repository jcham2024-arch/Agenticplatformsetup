# Changelog

All notable changes to `Agenticplatformsetup`. Format: Keep a Changelog; semver
per PLAN-2 §5 (MAJOR breaks session/ledger/RouteDecision/EP schemas; MINOR adds
EPs/fields/profiles; PATCH otherwise).

## [Unreleased]

### Added (2026-11-30)
- TypeScript runtime P6 complete (spec 09/15): src/ modules router, shared
  (types, canonical), loop-detector, rebuild, hydrator, wiki, sidecars,
  bootstrap, verify, export, examples — all eight CLI subcommands live
  (`node dist/src/cli.js`), zero runtime deps (ADR-0003). Gates 11–15 all
  green with recorded operator runs: routing parity, loop precision 100.0
  (10 fixtures), rebuild byte-identical x5, upgrade/downgrade export
  round-trip, 3 worked examples end-to-end. `npm test` = 54/54.
- Gate 12 closed: tests/fixtures/loops/ (8 loop / 2 clear sessions).
- Gate 13 closed (TS side): tests/fixtures/rebuild/ (5 event streams).
- Gate 14 closed: tests/fixtures/export/ (mixed + open-only frames).
- Gate 15 closed: examples/01-router-query, 02-stage-loop, 03-rebuild.
- constraints.py assert_all fixed (see Fixed).

### Fixed (2026-11-30)
- .agent/prompts/constraints.py assert_all computed missing = registry −
  provided, so hydrator's own defaults always raised (latent; twin never
  RUN before). Corrected to provided − registry per docstring intent.
- tests/ts golden resolution from compiled dist/tests/ts path; two review
  tests corrected (fuzzyMatch tokenization; rule-tier preemption).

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
