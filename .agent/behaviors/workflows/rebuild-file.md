# Workflow — rebuild a file to any state

For: recovering a historical version, or auditing what changed a file.

Source of truth: `.agent/logs/diff-log.jsonl` (schema: `specs/03`). The working tree
is downstream of the log.

1. Identify the target: file `path` + point in time (entry `id` or `seq`).
2. Find the latest verified snapshot at or before the target in
   `state/snapshots/` (`<sanitized-path>.<seq>.<sha8>`); if none, start from the
   `op=add` entry's full content.
3. Replay entries for that path in `seq` order up to the target, applying each
   diff/append text.
4. Verify after every step: current content hash must equal the entry's `after_sha`.
5. Any hash mismatch or chain gap = corruption. STOP. Report. Never skip an entry.
   Outside-the-log mutations are the usual cause — reconcile by hand before any
   further replay.
6. Write the rebuilt content + the list of replayed entries to the session log
   (never overwrite the live file without an APPROVAL gate when the rebuild
   replaces newer work).

P6: `src/cli/rebuild.ts` automates steps 2–5; until then this runbook is executed
by hand. Snapshots whose sha does not match the log entry at their `seq` are
discarded — replay starts from `add`.
