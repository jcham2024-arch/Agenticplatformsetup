# ADR-0004 — Canonical JSON serializer

- Status: accepted (2026-11-28)
- Context: Python `json.dumps` and TS `JSON.stringify` differ in key order and
  separators; byte-identical gates (G8–G13) would fail on cosmetics. E7.
- Decision: canonical form = **sorted keys recursively, no whitespace
  (separators `,`/`:`), UTF-8, no BOM, LF line endings, exactly one trailing \n per
  JSONL line, no wall-clock timestamps**. Python reference:
  `json.dumps(obj, sort_keys=True, separators=(",", ":"))` (tools/canonical_json.py,
  P6.1). TS mirror: `src/shared/canonical.ts`. Both sides MUST serialize through
  this before hashing or diffing.
- Consequences: existing JSONL files keep their recorded order (append-only logs
  are never rewritten); only NEW writes use canonical form. Cost if wrong: golden
  fixtures regenerate once at P6.1 — a one-time, declared migration.
