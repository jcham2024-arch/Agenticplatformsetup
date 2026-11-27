# Spec 11 — Documentation system (sidecars, lean code, wiki)

Three related rules: code stays lean, context lives in sidecars, humans get a wiki.

## Lean code + sidecar docs

- Code files carry minimal comments: one-line "why" where the code cannot show it,
  plus traps. No narrative comments, no history, no TODO essays. Target: code reads
  in one pass.
- Every `src/**/*.ts` file gets a sidecar `src/**/<name>.md` (same name, .md
  extension) once it exceeds ~40 lines or makes a non-obvious decision. Sidecar holds:
  purpose, design rationale (which spec/decision it implements), invariants it
  enforces, edge cases, pointers to related sidecars. ≤200 lines like everything else.
- The sidecar is the authority for "why"; the code is the authority for "what". When
  they disagree, both are wrong — fix the code and the sidecar in the same change.
- Edit protocol tie-in (spec 02): a code change and its sidecar update land in the
  same change set; a code-only diff that changes behavior is incomplete.
- Enforcement (required — no public precedent exists for same-name sidecars, and
  unenforced conventions decay): a check requires a sidecar for every `src/**/*.ts`
  over ~40 lines, and the diff log must show the sidecar entry in the same change set
  as the code.
- CONTEXT.md indexes sidecars like any file ("not listed = not authority" applies).
- Markdown contract files (core/, contracts/, behaviors/) do NOT get sidecars — they
  ARE documentation; spec references serve as their cross-links.

## Why sidecars (rationale)

Comments rot and bloat reads; separate docs drift. An adjacent same-name sidecar keeps
the 1:1 mapping visible in listings and diffs, leaves code token-lean (the agent loads
code without commentary weight, and loads the sidecar only when it needs the why),
and gives the wiki a clean source. Borrowed from the user requirement and Apex's
documentation discipline (CONTEXT.md §2 index + split parts), simplified to a
same-directory convention.

## Human-facing wiki (workspace root `wiki/`)

- `wiki/` = generated HTML from the framework's markdown (specs/, core/, contracts/,
  behaviors/, profiles/, PLAN.md). Human-facing: project owners read this, not the
  tree.
- One generator only (Alpha had two — cut): **`tools/build_wiki.py`, stdlib-only,
  lands at P5′** (WA-APS-001 Flaw 2 fix — the wiki gate no longer waits for P6);
  the TypeScript `src/cli/build-wiki.ts` (P6) is a performance rewrite of the same
  contract, not a new capability. Manifest-driven, no auto-discovery: the docs
  manifest lists `{layer, id, title, src, page, summary?}` — manifest order is nav
  order. Output: `wiki/index.html` (nav grouped by layer, client-side search over
  `wiki/search.json`, matched pages fetched on demand) + one page per source doc,
  breadcrumbs, build-time link check (broken internal link = build failure). Single
  self-contained CSS block, no external assets, no JS framework. Staleness guard:
  sha per source doc; only changed pages rebuild. Never an 18 MB single file.
- Regenerable and never hand-edited (constitution rule 12). Tracked in git (P6) so
  humans get docs without the toolchain; a stale wiki is a build artifact problem,
  not a docs problem — regenerate, never patch HTML by hand.
- Wiki nav follows the layer model (spec 01): Plan → Specs → Core → Contracts →
  Behaviors → Factories → Operations (logs/benchmarks).
- Size guardrail: if `wiki/` exceeds ~20 MB (Alpha's single-file wiki), switch to
  paginated output; the generator must keep pages independent.
- Agent-facing twin: the same manifest emits `wiki/llms.txt` (curated, context-sized
  index: H1 title, blockquote summary, H2 sections of `[name](path): notes`) and
  `wiki/llms-full.txt` (all pages concatenated), per the llmstxt.org convention —
  the agent-side entry point that complements the human HTML.

## What is NOT here

- No JSON/YAML mirror docs (Alpha's prompt-graph.json + .yaml sync tooling — cut; the
  JSON is generated, the markdown is the source).
- No 18 MB single-file wiki, no multi-page generator with search-index assets (Alpha
  had both — one lean generator).
- No doc-lint tooling beyond the existing checks (200-line gate, CONTEXT.md
  completeness, link check in build-wiki).
