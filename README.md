# Agenticplatformsetup

Cloud home for the base agent factory: a file-based `.agent/` framework that runs an
agentic workspace and stamps out child agent workspaces.

Start here:

- [AGENTS.md](AGENTS.md) — pointer contract: read order, roles, edit rule.
- [PLAN.md](PLAN.md) — goal, reviewed systems, research evidence, target structure, build phases, acceptance criteria.
- [PLAN-2.md](PLAN-2.md) — revised build plan (WA-APS-001 + WA-COMMERCIAL-001 ingestion): phase order, hard invariants, commercial boundary.
- [specs/](specs/README.md) — 15 build specs (framework, edit protocol, diff-log rebuild, roles, constitution, observation/recovery, logging, factory, TS runtime, context routing, documentation, Apex merge, memory+ledger, extension points, stdlib runtime).
- [instructions/BUILD-STEPS.md](instructions/BUILD-STEPS.md) — ordered build steps P1–P6 + v2 remaining phases.
- [CONTEXT.md](CONTEXT.md) — authoritative file index ("not listed = not authority").

State: `.agent/` framework built through P5 (see CONTEXT.md); P6/P6-alt pending
(needs shell + node on device; stdlib runtime is the default — PLAN-2 §8).

## The split

This repo is the **open source**: complete, standalone, MIT, stdlib-only, offline —
no license checks, no "upgrade to unlock". The paid product (Apex + GemUi) is
**additive, not a fork**: it implements the extension points defined in
[docs/extension-points.md](docs/extension-points.md) and never modifies this core.
Every byte a user produces is readable by this repo — downgrade is lossless.

## Skills

The framework ships with **zero skills** — the library is built by the user (or
imported). Deliberate: an empty library is auditable; a 3,520-skill library is not
(see `.agent/skills/index.md`).
