# Spec 12 — Apex merge design (framework = default state)

This framework is the **default, project-agnostic state**. Projects — Apex included —
instantiate it and override specifics. ApexAgentManagementChat's AGENT_RULES.md,
STANDARDS.md, phase packages etc. pertain to that project; they are a project layer on
top of the framework, never framework content. Merge = instantiation + adaptation, in
line with spec 08 inheritance rules.

## Relationship to spec 08 (child workspaces)

Apex is a child workspace with history. The stamp-out flow applies with an extra
"adopt" step: existing project docs are mapped onto the framework's layer model, and
project-specific rules move into marked override sections instead of being rewritten.

## Compatibility requirements on the framework (why merge is cheap)

The framework already mirrors Apex's conventions; these are now requirements, not
accidents:

| Apex convention | Framework counterpart | Status |
|---|---|---|
| Ordered session reading protocol (AGENT_RULES §1) | constitution reading protocol (spec 05) | same shape |
| Hard prohibitions = build failures | constitution hard rules + stop triggers | same shape |
| 200-line cap, named split parts | constitution rule 9 | identical |
| CONTEXT.md §2 index, "not listed = not authority" | CONTEXT.md (root), constitution rule 10 | format-compatible: §A always-loaded, §B on-demand, §logs, §state |
| HANDOFF.md tables (committed/remaining/unresolved) | HANDOFF.md format (spec 07-adjacent, Apex format) | identical |
| logs/ append-only (sessions, ci-runs, INCIDENTS, builds) | logs/ layout (spec 07) | identical formats |
| Edits as diffs/appends; rebuildable state | edit protocol + diff-log (specs 02–03) | framework-native; Apex adopts |

## Layering (precedence, high → low; nearest wins)

1. `managed` — org policy (`.agent/managed.json`); locks security keys; nothing below
   overrides it.
2. `session` — settings for one session/run.
3. `local` — `.agent/local/` (gitignored, never committed): per-machine overrides.
4. `project` — committed project layer: AGENT_RULES.md, CONTEXT.md rows, STANDARDS.md,
   `.agent/config/` local sections, logs/.
5. `user` — personal defaults across projects.
6. `core` — framework defaults; immutable for projects; changed only by a framework
   version bump.

Override marking: a JSON object carries `"override": true, "from": "<layer>"` and
replaces the core value whole (no line-level merge). A markdown section begins with
`> @override <reason>` and replaces the core section whole.

## Template-version tracking (offline, no git)

`.agent/FRAMEWORK.json` — cruft's `.cruft.json` model with a content hash instead of
a git commit:

```json
{"framework":"file-agent-framework","schema_version":1,
 "template":{"id":"file-agent-framework","version":"1.0.0",
             "snapshot":"sha256:<hex of template tree>"},
 "applied":"1.0.0",
 "skip":["logs/",".agent/local/"],
 "overrides":{"AGENT_RULES.md":"sha256:..."}}
```

Update procedure: `check` — recompute the template-tree hash, compare to `snapshot`;
`diff` — unpack the new snapshot to a temp dir, diff tracked files only (skip list +
local/ excluded; overridden files are flagged, never auto-merged); `update` — apply
as diffs via the edit protocol, then atomically rewrite FRAMEWORK.json. Transport is
a directory or tar via file tools — no network, no git.

## Merge procedure (Apex instantiation)

1. Stamp `.agent/` into the Apex repo root (spec 08 template). `VERSION` gets
   `-apex.1` suffix; write `.agent/FRAMEWORK.json` (version + snapshot hash); record
   the stamp in base logs/journal + CONTEXT.md children.
2. Map, don't move: AGENT_RULES.md stays Apex's project contract, referenced from
   `.agent/core/constitution.md` in a marked **Local rules (Apex)** section — Java/
   Maven prohibitions live there, not in core. Core never gains project specifics.
3. CONTEXT.md: merge the two indexes — framework §A/B tables + Apex's file index into
   one §2-style table set. Delete duplicate status docs (keep one).
4. logs/: Apex's existing logs/ layout already matches (spec 07 formats); add
   diff-log.jsonl + journal.md; nothing is rewritten (append-only).
5. Edit protocol activates for Apex files: all subsequent Apex edits go through
   diffs/appends + journal entries (Apex rules already demand this discipline).
6. Router config (spec 10): rule table stays default; the graph source points at
   Apex's CONTEXT.md-indexed docs (phase packages, specs, ADRs) — project config in
   `.agent/config/` Local section, not core.
7. Roles: default 3 (conceptualizer, taskmaster, integrator); Apex adds specialist
   profiles (coder, reviewer) via TEMPLATE when its benchmarks justify them.
8. Wiki: generate `wiki/` from Apex docs (build-wiki step) — humans get the HTML view
   of CONTEXT.md-indexed files.
9. Verify with the child checks (spec 08): ≤200 lines everywhere, CONTEXT.md complete,
   constitution loads, diff-log exists, gate files empty.

## Extension points and portability (added by WA-COMMERCIAL-001)

The Apex instantiation implements the framework's extension points EP-1…EP-8
(`docs/extension-points.md`, spec 14) — it never modifies core and never forks.
Merge-specific rules: paid files live under `.agent/.enterprise/` (excluded from
open-source scans, never deleted); paid ledger events are namespaced
(`ext.<vendor>.<event>`, vendor-chosen) and preserved-then-ignored by open
source; `wa export --format=open-
source` produces a workspace the open-source bootstrap reads with zero loss, and
the upgrade/downgrade fixtures (WA-COMMERCIAL §5.3) are release gates on BOTH
sides. `docs/compatibility.md` (P5′) records the framework↔Apex version matrix
and the 90-day MAJOR migration policy.

## What must NOT happen

- No framework code or contract absorbing Apex specifics (Tier-0 dependency rules,
  Maven commands, Java prohibitions) — those are override-layer content.
- No second copy of overlapping contracts: reading protocol, 200-line rule, index
  rule exist once (core/constitution), Apex docs cross-reference instead of restating.
- No history rewrite: Apex logs and docs are append-only; adoption is forward-only.

## Versioning

Base `.agent/VERSION` bumps semver-ish; Apex's suffix records the base version. A
framework upgrade re-stamps changed core files via diffs (spec 08 upgrade path);
override sections are never touched by upgrades.
