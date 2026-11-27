# benchmarks/

`metrics.jsonl` records one object per task. Benchmarks exist to drive decisions
(add a role, change an edit format, retire a rule); a metric nobody acts on gets
dropped.

| Metric | Definition |
|---|---|
| completion rate | tasks completed without escalation / tasks attempted |
| retries per task | re-issued failed actions per completed task |
| pass@1 / pass@3 | first-attempt and within-3-attempts success on repeated task types |
| cost per successful task | tokens or runs per success (recorded when measurable) |
| apply success rate | successful edits / edit attempts (edit protocol) |
| lazy-edit rate | edits that silently no-op / edits attempted |

P6 adds the dataset/scorer/experiment shape (spec 09): datasets = versioned task
files, scorers = deterministic checks, experiments = run + score + compare.
`metrics.jsonl` line shape: `{"schema_version":1,"ts":"...","task":"...","metrics":{...}}`.
