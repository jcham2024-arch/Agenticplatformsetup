# ADR-0001 — Record architecture decisions

- Status: accepted (2026-11-27)
- Deciders: operator + base-agent-factory agents
- Context: three repos (this MIT framework; Apex enterprise; GemUi UI) now share
  contracts. Spec changes after P3 were previously untracked — no way to know why a
  schema or boundary rule looks the way it does, and nothing stops a silent
  contradiction between specs.
- Decision: adopt Michael Nygard's lightweight ADR format. Every architecture-
  relevant decision gets a numbered `docs/adr/NNNN-<slug>.md` with Status /
  Context / Decision / Consequences. `docs/adr/README.md` is the index. Spec
  changes after P3 REQUIRE a linked ADR in the same change (constitution rule 10
  discipline: index updates land with the change).

## ADR-0002 — Directory naming: built OOP hierarchy vs upgrade-doc tree (accepted, 2026-11-27)

- Context: `AGENTICPLATFORMSETUP-UPGRADE.md` §3.2 names `rules/`, root-level
  `stages/`, `workflows/`, `context/`. The built framework (P1–P5) uses
  `contracts/` (segregated interfaces), `behaviors/stages|workflows` (application
  layer), `state/` (regenerable) — the PoEAA OOP hierarchy the operator mandated.
- Decision: keep the built names; map `rules/` ≡ `contracts/`, `stages/|workflows/`
  ≡ `behaviors/*`, `context/` ≡ `state/` in every cross-repo doc and the
  extension-point schema references. No renames (30-file churn for zero behavior).
- Consequences: docs from the upgrade doc need the mapping when read literally;
  recorded here and in PLAN-2 §2. Cost if wrong: a reader following §3.2 verbatim
  creates duplicate directories — caught by the CONTEXT.md index rule.
