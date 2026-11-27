# semantic/ — cold tier

Distilled lessons, typed, YAML front matter (spec 13). One lesson per file,
`L<NNN>-<slug>.md`. Front-matter schema:

```yaml
id: L001
created: YYYY-MM-DD
source: <run-id or session ref>
applies_to: [<path glob or task-type>]
lesson: <one line, the transferable rule>
```

Injected only when the router selects a lesson whose `applies_to` matches the current
task. Stage 04 writes lessons here AND to `logs/journal.md`. Seeded at P3-mem from
the P1–P5 build record (`logs/sessions/2026-11-26-p1-p5-build.md`); ≥5 lessons
required at seed (spec 13 gate 3).
