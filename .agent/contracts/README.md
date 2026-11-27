# contracts/ — load-on-demand index

Segregated interfaces (spec 01). Behaviors depend on these contracts, never on
concrete tools (dependency inversion). Not always-loaded — the constitution is.

| File | Loads in | Governs |
|---|---|---|
| `edit-protocol.md` | 03-execute (and any mutation) | diffs/appends only, journal every mutation |
| `observation.md` | 04-verify, validators | status/summary/next_actions/artifacts shape |
| `recovery.md` | any failure path | root-cause hint, safe retry, stop condition |
| `verification.md` | 04-verify | evidence rules for every claim |
| `context-budget.md` | 01-navigate, stage transitions | what loads, compaction at boundaries |
