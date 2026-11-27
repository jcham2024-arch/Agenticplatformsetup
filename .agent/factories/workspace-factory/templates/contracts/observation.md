# Contract — observation

Every tool response the framework produces (validators, workflow outputs, journal
tools) reports four fields:

| Field | Content |
|---|---|
| `status` | `success` \| `warning` \| `error` |
| `summary` | one line: what happened |
| `next_actions` | 1–3 concrete follow-ups (command or file to touch next) |
| `artifacts` | paths / IDs produced or touched |

Anti-pattern (banned): output that says what happened but not what to do next.
