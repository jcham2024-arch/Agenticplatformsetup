# tests/

Fixtures and conformance suites. Everything here runs via CI or
`python3 -m unittest discover -s tests -p '*_test.py'`.

| Path | Covers | Gate |
|---|---|---|
| `fixtures/routing/routing-50.json` | 50 routing queries + expected tier distribution | gate 11 (rules ≥60%, classifier ≥30% of remainder, FUZZY <10%) |
| `extension_points/ep_conformance_test.py` | EP-1…EP-8 artifact inventory + reference-impl behavior (EP-2/4/5/7/8; EP-1/3/6 stubs) | `extension-points-conformance` CI job |
| `fixtures/loops/` | 10 loop-fixture sessions | gate 12 (precision ≥0.8) — seeded from the signals in spec 15 |
| `fixtures/rebuild/` | 5 rebuild fixtures | gate 13 (byte-identical state) |
| `fixtures/export/` | upgrade/downgrade fixtures | release gates (WA-COMMERCIAL §5.3) — paid side lands there |
