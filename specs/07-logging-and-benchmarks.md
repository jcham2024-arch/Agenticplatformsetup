# Spec 07 — Logging discipline and benchmarks

Apex logging convention (user requirement) ported to this framework. Logs are
append-only, tracked in git (P6), and indexed in CONTEXT.md.

## logs/ layout

| Path | Content | Format |
|---|---|---|
| `logs/diff-log.jsonl` | every file mutation | JSONL, schema in specs/03 |
| `logs/journal.md` | work / error / lesson / decision entries (stage 03 + 04) | dated entries, one kind per entry |
| `logs/sessions/YYYY-MM-DD-<slug>.md` | one summary per session | format below |
| `logs/builds/YYYY-MM-DD/` | raw check/build output per session | named files, e.g. `linecheck.log` |
| `logs/ci-runs.md` | CI/remote runs | table below |
| `logs/INCIDENTS.md` | notable failures | format below |

## Formats

### session summary (`logs/sessions/`)

```
# YYYY-MM-DD <slug>
Objective:
Found:
Changed: numbered, typed like `fix(S3.1): <what>`
Verified: <command> → <exact exit code>, log path
Open items:
```

### ci-runs.md

`| run# | date | branch | sha | result |` — one row per CI run; result is
success/failure, never "ok".

### INCIDENTS.md

One entry per notable failure: `failure / root cause / fix / derived rule`.
The derived rule is the reusable lesson; a rule born from an incident lands in
contracts/ or core/constitution.md in the same session, referenced from the incident entry.

### journal.md (knowledge log, from Alpha)

Stage 03 appends `work:` and `error:` entries; stage 04 appends `lesson:` and
`decision:` entries. Stage 01 starts by searching the journal — planning reuses prior
lessons instead of rediscovering them.

## Verification protocol (stage 04)

- Never claim a check passed from memory. Report the exact command and exit code.
- Every claim of done/green carries: command, exit code, log path.
- A check not run is a check that failed (constitution rule 3).

## benchmarks/

`benchmarks/README.md` defines, `metrics.jsonl` records (one object per task):

| Metric | Definition |
|---|---|
| completion rate | tasks completed without escalation / tasks attempted |
| retries per task | re-issued failed actions per completed task |
| pass@1 / pass@3 | first-attempt and within-3-attempts success on repeated task types |
| cost per successful task | tokens or runs per success (recorded when measurable) |
| apply success rate | successful edits / edit attempts (edit protocol) |
| lazy-edit rate | edits that silently no-op / edits attempted |

Benchmarks exist to drive decisions (add a role, change an edit format, retire a rule).
A metric nobody acts on gets dropped — keep the log lean, like the diff log.
