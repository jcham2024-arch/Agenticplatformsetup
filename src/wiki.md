# wiki.md — sidecar for src/wiki.ts

## Purpose

TS port of `.agent/tools/build_wiki.py` (spec 11): manifest-driven static
HTML wiki + llms.txt. One generator; manifest order is nav order; no
auto-discovery. Never hand-edited — regenerate (constitution rule 12).

## Design rationale

- Same artifacts as the twin: `<page>.html` per doc, `search.json`,
  `llms.txt`, `llms-full.txt`, `index.html` with the client-side filter
  script — same CSS, same escaping rules.
- Cross-runtime byte parity (2026-11-30 review fix): artifacts follow the
  Python twin exactly — html.escape quote semantics, default
  json.dumps separators/insertion order in search.json (title, page, sha,
  layer), llms.txt header + bullet list, llms-full.txt "=====" blocks,
  page breadcrumb `← wiki / layer`, sha256[:8] fingerprints, `- ` bullets
  and blank-line drops in the markdown subset.
- Build-time link check: a manifest `src` that does not resolve is a build
  FAILURE (`errors`), not a skipped page.
- Determinism (gate 10): no timestamps anywhere in output; `wikiCheck`
  builds twice and compares every produced file byte-for-byte.

## Invariants enforced

- Spec 11 contract: manifest-driven only; broken internal link = failure.
- Determinism: two consecutive builds byte-identical or the gate fails.

## Edge cases

- Minimal markdown subset only (headings, fences, paragraphs) — matches the
  twin's `_md_to_html`; richer constructs pass through as escaped text.
- Custom `manifest`/`outDir` options exist for the broken-link unit test;
  production calls use the repo manifest and `wiki/`.

## Related

- `tests/ts/wiki.test.ts` — gate-10 determinism, llms coverage, broken-src.
- Manifest: `.agent/prompts/docs-manifest.json`.
- Python twin: `.agent/tools/build_wiki.py`.
