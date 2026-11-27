# Spec 03 — Diff log and rebuild-to-any-state

User scope rule: **rebuild a file to any state**, with a **lean diff log**.

## The log

`.agent/logs/diff-log.jsonl` — append-only, one JSON object per line, UTF-8.
Never rewrite, never reorder, never delete. Compaction (if ever needed) happens only
by archiving to `state/` with a snapshot, never in place.

### Schema (one line)

```json
{"id":"uuid4","ts":"2026-01-01T00:00:00Z","agent":"taskmaster","session":"s-001","seq":3,
 "path":"src/a.py","op":"modify","before_sha":"<sha256>","after_sha":"<sha256>",
 "diff":"<unified diff or anchored replace text or null>","parent":"<previous entry id or null>",
 "meta":{"tool":"edit_file","bytes":412}}
```

Field rules:

- `id`: uuid4; `parent`: id of the previous entry for the same `path` (chain), else null.
- `seq`: monotonic per log (global append counter, derived from line count at append time).
- `op`: `add` | `modify` | `replace` | `append` | `delete` | `rename`.
  `append` entries carry the appended text in `diff` and no anchor. `add` carries the
  full initial content in `diff`. `delete`/`rename` set `after_sha` accordingly.
- `before_sha`/`after_sha`: SHA-256 of file content before/after the mutation
  (empty file = sha of empty string). `rename` also records `"rename_from"`.
- `diff`: unified diff for `modify`/`replace`; appended text for `append`; full content
  for `add`; null when operation is structural only.

## Ordering guarantee (write-ahead discipline)

Append the log entry **immediately after** the mutation succeeds and **before** any
other file work continues. A crash between mutation and append leaves the file ahead of
the log; stage 04 verify detects this as a `before_sha` mismatch on the next entry and
repairs by re-snapshotting (never by silently re-writing history).

Run-state vs file-state (revised by spec 13): the diff log is the FILE-state WAL;
`.agent/ledger/events.jsonl` is the SESSION-state WAL (typed events, replayed by
`tools/rebuild.py`). Per-step run records live in the session log (`{stepId,
status, result, ts}`). A file mutation appears in both. Claude SDK's split (sessions
persist conversation; file checkpointing persists files) matches this design.

## Rebuild-to-any-state

Given a target `path` and a point in time (entry `id` or `seq`):

1. Find the latest **snapshot** of that file at or before the target: `state/snapshots/`
   stores the last verified content per file (written every N=50 entries for that path,
   or at session end, whichever first; snapshot filename: `<sanitized-path>.<seq>.<sha8>`).
2. Start from the snapshot (or, if none, from `op=add`'s `diff` full content).
3. Replay log entries for that path in `seq` order up to the target, applying each
   `diff`/append text.
4. Verify after every step: current hash must equal the entry's `after_sha`.
5. **Any hash mismatch or chain gap = corruption. Stop. Report. Never skip an entry.**
6. Result: rebuilt content + the list of entries replayed, written to the session log.

Outside-the-log mutations (manual edits, tools that bypass the protocol) are the main
corruption source; they are detected by step 4 and must be reconciled by hand before
any further replay. The log is the authority; the working tree is downstream of it.

## JSON Patch (RFC 6902): not used for code

Raw unified diff + SHA-256 is universal, human-reviewable, and sufficient for text
files. JSON Patch applies only to structured JSON state files if a need appears;
documented here so the decision is recorded, not re-litigated.

## What exists elsewhere (avoid rebuilding it)

- Git (P6) already gives full-tree snapshots and diffs; the diff log exists because
  commit granularity is coarse and messages are prose, not schema. Log entries may
  reference a git SHA in `meta` once git exists.
- AndroidHarness `file_history`/`file_restore` is platform-level undo; the diff log is
  the framework-level, portable journal that works in any harness.

## Snapshot lifecycle

- Snapshots are **regenerable state** (that is their purpose) but also the replay
  shortcut — so they are verified, not blindly trusted: a snapshot whose sha does not
  match the log entry at its `seq` is discarded and replay starts from `add`.
- Rebuild procedure lives as a runbook: `.agent/behaviors/workflows/rebuild-file.md`.
Persistence note (PoEAA): the log is the Unit of Work write-ahead log; P6 TypeScript
accesses it only through a DiffLogRepository (`src/repositories/`) — no caller reads or
writes `logs/` directly.
