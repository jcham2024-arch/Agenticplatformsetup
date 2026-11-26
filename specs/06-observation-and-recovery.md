# Spec 06 — Observation contract and error recovery contract

Source: agent-harness-construction. These two contracts make tool results and failures
actionable instead of opaque — the biggest lever on completion rate.

## Observation contract

Every tool response the framework produces (scripts, validators, workflow outputs)
reports four fields:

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

Harness-native tools (edit_file, apply_patch, ...) already return structured results;
the contract binds anything the framework itself executes or documents as a step.
Anti-pattern (banned): output that says what happened but not what to do next.

## Error recovery contract

Every error path in framework code and runbooks defines:

1. **root cause hint** — the 1–2 most likely causes, checked in order;
2. **safe retry** — the one corrected retry that is allowed (with what input change);
3. **stop condition** — when to stop retrying and escalate.

Example (edit protocol failure):

```
root cause hint: anchor drifted (whitespace/indentation) or file changed since last read
safe retry: re-read the file, rebuild the diff against current content, retry once
stop condition: second failure → stage 04 reports; rebuild from diff log if tree corrupted
```

This shape is mandatory in: runbooks (behaviors/workflows/), validator outputs, and the
recovery column of spec tables. An error message without next_actions is a bug.

## Context budget contract (contracts/context-budget.md)

1. Always loaded: constitution + active profile only. Everything else loads on demand
   via contracts/README and the CONTEXT.md index.
2. References over inlining: point at files; never paste long documents into prompts.
3. Compact at stage boundaries, not arbitrary token thresholds: stage transitions are
   the natural compaction points — archive the stage's session-log tail to logs/, write
   a summary, snapshot state; the next stage loads the summary, never the raw log
   (Claude SDK PreCompact/PostCompact pattern).
4. One registry, one index, one log — context duplicates forbidden (spec 01 invariants).

## Tool granularity (for the P6 script layer)

- Micro-tools for high-risk operations (delete, rebuild-overwrite, secret touch).
- Medium tools for the common read/edit/search/journal loop.
- No catch-all tool; no macro-tool unless round-trip overhead is measured to dominate.
- Stable, explicit names; narrow schema-first inputs; deterministic output shapes
  (the observation contract above).

## Hook registry and permission order (Claude Agent SDK pattern, P6)

Checked in order at the tool boundary: 1. PreToolUse hooks (edit-protocol check before
any mutation; veto with reason) → 2. deny rules (hard-blocked tools/paths) → 3. ask
rules (APPROVAL gate, runs/<task>/gate.json) → 4. permission mode (config/routing.json)
→ 5. allow rules. PostToolUse audits; Stop hook flushes run state. Hooks are TS
callbacks in a registry file; a tripped guardrail (spec 09) halts the run with an
ESCALATION. Hard denies live outside the callback so they survive a buggy core.
