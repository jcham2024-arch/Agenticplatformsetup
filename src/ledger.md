# ledger.md — sidecar for src/ledger.ts

## Purpose

Append-only JSONL event writer for TypeScript runtime callers. It mirrors the
Python `.agent/core/ledger.py` contract: every event gets `id`,
`schema_version`, `seq`, and `ts`.

## Invariants

- `seq` is one greater than the last valid event in the target file.
- Events are serialized with `canonicalLine()`.
- Arguments are not part of the helper contract; callers choose the payload.
- The writer does not repair malformed history; rebuild owns corruption checks.
