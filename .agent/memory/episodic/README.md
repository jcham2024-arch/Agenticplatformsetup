# episodic/ — warm tier

Session summaries indexed by `run-id`, SHA-chained (spec 13). One markdown file per
run: `<date>-<slug>.md` with YAML front matter:

```yaml
---
run_id: <run-id>
date: YYYY-MM-DD
prev_run_id: <run-id or null>
prev_sha: <sha256 of previous summary, or "genesis">
sha: <sha256 of this summary's body>   # offline: "uncomputed:offline" + fp
fp: {bytes: N, lines: M}               # offline fingerprint until P6-alt
summary_ref: logs/sessions/<file>      # the human-facing summary this distills
---
<one-paragraph distillation: what happened, what changed, evidence pointers>
```

`index.json` is the chain head (schema_version 1). Broken chain = corruption stop
(constitution rule 3). Offline runs record `uncomputed:offline` + fingerprint;
`tools/rebuild.py` (P6-alt) computes and backfills real SHA-256 values.
