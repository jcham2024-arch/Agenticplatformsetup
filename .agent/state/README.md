# state/ — regenerable

Wipeable at any time (constitution rule 12). Nothing that cannot be regenerated
lives here.

- `snapshots/` — verified rebuild points written during stage 03/04; filename
  `<sanitized-path>.<seq>.<sha8>`; verified against `logs/diff-log.jsonl` on replay
  (a snapshot whose sha does not match the log entry at its `seq` is discarded).
- P6 adds generated `graph.json` + `manifest.json` (spec 10) — never hand-edited.
