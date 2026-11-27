# DIAGNOSTIC-P0 — state check before the WA-APS-001 / WA-COMMERCIAL-001 ingestion

Date: 2026-11-27. Method: file tools + GitHub Git Data API (no shell in session).
Authority: `AGENTICPLATFORMSETUP-UPGRADE.md` (WA-APS-001) §4 Phase 0,
`COMMERCIAL-ARCHITECTURE.md` (WA-COMMERCIAL-001).

## 1. What exists (verified)

- P1–P5 built and pushed: commit `07ffd5b9` on `main` (repair commit on top of
  `7223c9df`, which landed the P1–P5 build). 80 files: PLAN.md, 12 specs,
  instructions/BUILD-STEPS.md, root contract files (AGENTS/CONTEXT/HANDOFF/README),
  and the full `.agent/` tree (core, registry, profiles, contracts, behaviors,
  factories + 18 templates, skills/index, benchmarks, config, logs incl. the
  8-entry diff-log journal, state, runs).
- Verified file-for-file after the repair: recursive listing sizes match the
  workspace; 11 raw-content fetches correct (root AGENTS/CONTEXT/HANDOFF,
  .agent/VERSION, core/constitution, diff-log.jsonl, profiles/conceptualizer,
  contracts/edit-protocol, .agent/README, templates registry, INCIDENTS).

## 2. What happened between builds (record, not blame)

1. The first push (`7223c9df`) rotated blob↔path assignments during hand-assembled
   tree JSON: root files and ~20 framework files held neighboring files' content.
   Caught by an external review of the repo; repaired in `07ffd5b9` by re-binding
   every path to its verified blob (sizes unique per file) and re-posting PLAN.md
   and root README.md from the workspace.
2. A workspace **rewind** at 2026-11-27T01:08:47Z deleted the local `.agent/` tree,
   root contract files, and the SDD ledger (`.superpowers/sdd/BUILD-STEPS/`).
   Recovered from file-history: CONTEXT.md (4057 B, sha-verified), HANDOFF.md
   (3144 B). The ledger is gone for good; the execution record is now
   `logs/sessions/2026-11-26-p1-p5-build.md` + git history (`7223c9df`, `07ffd5b9`).
3. Remaining local gaps after recovery: `.agent/` subtree and root AGENTS.md are
   local-missing but correct on the remote; the remote is canonical until the next
   sync.

## 3. Discrepancies vs WA-APS-001 §3.2 (target tree)

| Upgrade-doc item | State | Action |
|---|---|---|
| `tools/` (stdlib runtime) | missing | P6-alt (spec 15) |
| `bootstrap.py` | missing | P6-alt |
| `memory/` (working/episodic/semantic) | missing | P3-mem (spec 13) |
| `ledger/events.jsonl` | missing (only `logs/diff-log.jsonl` exists) | P3-mem (spec 13) |
| `prompts/` (graph, envelope, prefixes, constraints) | missing | P2′ (spec 13/15 scope note) |
| `context/` (graph, manifest, shards) | `state/` holds the role | mapped: `state/` ≡ `context/` (ADR-0002) |
| 3rd role (integrator) | missing — 2-role god-role (Flaw 4) | P2′ (spec 04 rev) |
| Cascade router classifier tier | missing — rules+FUZZY only (2-tier) | P4′ (spec 10 rev) |
| Loop detector | missing | P6-alt (spec 15) |
| `build_wiki.py` at P5 | missing — wiki gate unmet | P5′ (spec 11 rev) |
| spec-gap protocol | missing | P2′ (constitution + workflow) |
| CI (`.github/workflows/`) | missing (Flaw 5) | P1′ |
| `docs/adr/` | missing (Flaw 5) | P1′ |
| `docs/extension-points.md` | missing | P1′ (WA-COMMERCIAL §8.1) |
| `docs/compatibility.md` | missing | P5′ (WA-COMMERCIAL §8.1) |
| LICENSE / CHANGELOG / CONTRIBUTING / .gitignore / tests/ / examples/ | missing | P1′ / P6-alt |
| GemUi out-of-scope statement | missing (Flaw 6) | PLAN-2 §7 |
| Empty-skill rationale (Flaw 7) | partial — skills/index only | PLAN-2 §7 |
| `profiles/*.yaml` + `*.md` pairs | missing (gate: 3+3) | P2′ |
| Root `AGENTS.md` as router | correct after repair (860 B pointer) | none |

## 4. Drifts found and fixed during this diagnostic

1. `instructions/BUILD-STEPS.md` said `.agent/FRAMEWORK.json`; the built tree has
   `.agent/config/FRAMEWORK.json` — v2 build steps standardize on the built location.
2. Lost SDD ledger → HANDOFF.md execution-record pointer now names the session
   summary + commits instead.

## 5. Verdict

Phase 0 complete. The framework is P1–P5-complete and correct on `main`
(`07ffd5b9`), but has no runtime, no CI, no memory/ledger tiers, no extension-point
docs, and a 2-role god-role — exactly the seven flaws of WA-APS-001 §1. Proceed to
the revised phase order (PLAN-2.md §3): P1′ → P3-mem → P2′ → P4′ → P5′ → P6-alt →
P6 → P7. Gates are authored in this pass and execute when shell/CI is available
(no shell in this session — recorded per verification.md).
