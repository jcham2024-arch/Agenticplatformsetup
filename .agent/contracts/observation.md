# Contract — observation

Every tool response the framework produces (validators, workflow outputs, journal
tools) reports four fields:

| Field | Content |
|---|---|
| `status` | `success` \| `warning` \| `error` |
| `summary` | one line: what happened |
| `next_actions` | 1–3 concrete follow-ups (command or file to touch next) |
| `artifacts` | paths / IDs produced or touched |

Example (validator output):

```
status: error
summary: 2 of 31 files exceed 200-line cap
next_actions: run src/cli/check-lines.ts after splitting specs/03; re-run registry validation
artifacts: .agent/logs/builds/2026-01-01-linecheck.log
```

Harness-native tools already return structured results; this contract binds anything
the framework itself executes or documents as a step. Anti-pattern (banned): output
that says what happened but not what to do next.
