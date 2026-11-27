# memory/ — three tiers (spec 13)

Hot → cold. Format: markdown + YAML front matter, human-readable, no binary, no
proprietary fields (portability rule, spec 14). All tiers are schema-versioned where
JSON appears (`memory/episodic/index.json`).

| Tier | Path | Content | Injection | Budget |
|---|---|---|---|---|
| working | `working/` | current session: last 5 turns, active task, constraints | every turn, at session start | < 500 tokens at start |
| episodic | `episodic/` | session summaries indexed by `run-id`, SHA-chained | on demand (router asks "what did we do last session on X?") | per-query ceiling (spec 10) |
| semantic | `semantic/` | distilled lessons, typed, YAML front matter | only when the router selects a lesson applying to the current task | per-lesson |

Rules:

- Stage 04 writes lessons to `semantic/` AND `logs/journal.md` (journal = human log,
  semantic = machine-queryable).
- Episodic chain: each summary names the previous `run-id` + `prev_sha`; chain head in
  `episodic/index.json`. Broken chain = corruption stop (constitution rule 3).
- Working memory is regenerable from the ledger (`tools/rebuild.py`, P6-alt) — `state/`
  semantics, not sacred log.
- sha values recorded while offline carry `uncomputed:offline` + a bytes/lines
  fingerprint; `rebuild.py` computes real SHA-256 at P6-alt (P5 Ruling, spec 03).
