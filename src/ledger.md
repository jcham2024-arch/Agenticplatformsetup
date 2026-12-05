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
- Cross-process safety (hardening pass): a `<path>.lock` sentinel acquired
  O_EXCL guards the read-last-seq + append pair; a lock older than 5 s is
  stale and removed, a live lock past the deadline fails the append loudly.
  Same algorithm as the flock fallback in `.agent/core/ledger.py`.
