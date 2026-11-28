# INCIDENTS

Append-only. One entry per notable failure:
`failure / root cause / fix / derived rule`. The derived rule lands in `contracts/`
or `core/constitution.md` in the same session, referenced from the entry.

| date | failure | root cause | fix | derived rule |
|---|---|---|---|---|
| 2026-11-28 | first gate RUN: 3 of 9 gates FAIL | (1) grep gate contained its own needles; (2) bootstrap parsed pretty .json as JSONL; (3) classifier calibration + fixture contradicted the gate formula | (1) composed needles; (2) .json whole / .jsonl per line; (3) min(sum,0.95) + fixture 35/11/4 | A grep gate must not contain its own needle — compose it (L001-class); fixture distributions must be derived FROM the gate formula, not authored independently |
