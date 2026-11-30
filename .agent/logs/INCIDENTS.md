# INCIDENTS

Append-only. One entry per notable failure:
`failure / root cause / fix / derived rule`. The derived rule lands in `contracts/`
or `core/constitution.md` in the same session, referenced from the entry.

| date | failure | root cause | fix | derived rule |
|---|---|---|---|---|
| 2026-11-28 | first gate RUN: 3 of 9 gates FAIL | (1) grep gate contained its own needles; (2) bootstrap parsed pretty .json as JSONL; (3) classifier calibration + fixture contradicted the gate formula | (1) composed needles; (2) .json whole / .jsonl per line; (3) min(sum,0.95) + fixture 35/11/4 | A grep gate must not contain its own needle — compose it (L001-class); fixture distributions must be derived FROM the gate formula, not authored independently |
| 2026-11-30 | routing-50.json contained router.py source — on remote since the P6-alt commit (ca82e6d) AND on the device worktree after `git reset --hard`; last good copy destroyed by the reset; CI gate 11 + lint finally exposed it (first CI run ever to execute gate 11) | sha-rotation recurrence #2 (L001-class): the fixture blob in the P6-alt commit held neighboring router.py content, verified only by the operator's local untracked copy that CI never saw; the reset then made the corrupt tracked blob canonical | fixture rebuilt from the frozen golden contract (35 rule / 12 classifier / 4 fuzzy = 51 queries, pct 68.6/75.0/7.8) and verified against both runtimes; distribution byte-parity with tests/golden unchanged | Content-verify every committed blob against its on-disk source at commit time (remote AND local copies drift independently); a gate that has never run in CI is a gate that has never run (L008) |
