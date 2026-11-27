# Contributing

## What this repo is

The open-source, MIT-licensed base agent factory (`Agenticplatformsetup`): a
portable `.agent/` seed + Python-stdlib runtime. Complete and standalone — it
works forever without any paid component (see `COMMERCIAL-ARCHITECTURE.md`).

## The boundary (read before your first PR)

- **Paid features go to the paid repo** (ApexAgentManagementChat / GemUi). A
  feature that needs a license check, multi-tenancy, or a UI belongs there — not
  here behind a flag. CI blocks `if licensed:`-style branches (`no-paid-leakage`).
- This repo is **stdlib-only** (Python 3.11+) and offline. No commercial SDKs, no
  cloud libraries, no network calls.
- Do not modify files under a paid override layer (`.agent/.enterprise/` would be
  one, if present — it is excluded from scans and never deleted).

## How to work here

1. Read `AGENTS.md`, then `.agent/core/constitution.md` (15 hard rules), then the
   relevant spec in `specs/` and `PLAN-2.md` for phase context.
2. Edits to existing files are **diffs or appends only**; every mutation is
   journaled to `.agent/logs/diff-log.jsonl` (schema: `specs/03`).
3. Files ≤200 lines; splits get cross-references and a same-change `CONTEXT.md`
   update ("not listed = not authority").
4. Spec changes after P3 require an ADR in `docs/adr/` (ADR-0001 explains the
   process).
5. Every claim of done/passing cites the command + exit code (or, in file-tools
   mode, the exact check performed). A check not run is a check that failed.
6. New JSON state/config carries `schema_version`; evolution is additive-only.

## CI

`.github/workflows/ci.yml` runs: `lint`, `test`, `build`, `verify`,
`no-paid-leakage`, `extension-points-conformance`. All six must pass. Until the
P6-alt runtime exists, `test`/`build`/`verify` run over docs fixtures; they
tighten as `tools/` lands.
