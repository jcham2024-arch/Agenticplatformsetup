# APS-FEATURES-001 conformance plan — Part 3

## Phase 3 — Lifecycle hooks

### Task 3.1 — Decide and document the hook config contract

**Files:** `.agent/config/hooks.json`, `docs/adr/ADR-0004-hooks-contract.md` if a
new ADR number is free  
**Operation:** modify/add.

The attached document and current repository use different schemas. Use the
attached event-keyed schema because it supports matcher groups, command and HTTP
handlers, and multiple lifecycle events. Make migration additive: the loader may
accept the old flat list for one release, but document and test that behavior.

Record decisions for:

- `defer` semantics: proceed under the normal permission preset.
- Handler failure policy: non-blocking by default and journaled.
- HTTP timeout/failure policy: non-blocking by default and journaled.
- `updatedInput` merge policy: replace the whole tool input, not a deep merge.

### Task 3.2 — Write failing hook lifecycle tests

**Files:** `.agent/tools/ptc_hooks_gates_test.py`  
**Operation:** targeted diff.

Tests must prove:

- `deny > defer > ask > allow`.
- `updatedInput` reaches both permission checking and tool execution.
- `defer` proceeds to the permission preset.
- Command and HTTP handlers receive the documented JSON payload.
- `PostToolUse` runs only after success and can replace tool output.
- `PostToolUseFailure` runs after failure.
- `HookDenied` is recorded with the documented fields.
- Missing config and empty config produce no hook overhead or failure.

### Task 3.3 — Implement the four-decision hook registry

**Files:** `.agent/core/hooks.py`  
**Operation:** targeted diff.

Precedence: `deny > defer > ask > allow`. Keep the real
`hookSpecificOutput.permissionDecision` schema. Add `defer` to the valid set.
Return the winning decision, reason, rewritten input, and visible failures.

### Task 3.4 — Implement command and HTTP handlers

**Files:** `.agent/core/hooks.py`  
**Operation:** targeted diff.

- Command handler: JSON on stdin; parsed JSON on stdout; non-zero exit is a
  visible failure.
- HTTP handler: POST JSON payload; accept a JSON response; timeout is a visible
  failure. No credentials or tokens in config; honor an explicit environment
  variable name if authentication is later needed.

### Task 3.5 — Wire all lifecycle events into the executor

**Files:** `.agent/core/executor.py`, `.agent/core/hook_bridge.py`  
**Operation:** targeted diff.

Order:

1. `PreToolUse`; block or rewrite before permission checking.
2. Permission preset check.
3. Tool execution.
4. `PostToolUse` after success, with optional `updatedToolOutput`.
5. `PostToolUseFailure` after failure.

Journal `HookDenied`, hook failures, and post-hook results as canonical event
types. Ensure an exception in a post hook cannot corrupt the tool result.

### Task 3.6 — Add TypeScript hook parity

**Files:** `src/hooks.ts`, `src/cli.ts`, `src/hooks.md`  
**Operation:** add/modify.

Mirror config parsing, decisions, precedence, command handling, HTTP handling,
and output replacement.

### Task 3.7 — Phase 3 gate

```bash
python3 -m unittest discover -s .agent/tools -p '*_gates_test.py' -v
python3 .agent/tools/verify.py --fixtures
npm run typecheck
npm test
```

Manual proof must demonstrate one denying `PreToolUse` hook, one rewritten input,
one successful `PostToolUse` HTTP record, and the full precedence order.

**Commit:** `feat(hooks): add four-decision lifecycle hooks`

Stop and report the gate. Do not start Phase 4 without approval.

## Phase 4 — Session replay and derivation

### Task 4.1 — Write failing replay tests

**Files:** `.agent/tools/ui_gates_test.py`  
**Operation:** targeted diff.

Tests must prove:

- Events render in `seq` order with `seq`, `ts`, `type`, and summary.
- `--json` emits one valid JSON object per event.
- `--step 5` emits every event with `seq <= 5`.
- A truncated trailing line is ignored.
- A malformed non-trailing line fails with a clear error.
- `derive_messages()` maps only user input, assistant text, and tool results into
  model-visible messages.
- Derived messages match the hydrator/model-history contract for the same run.

### Task 4.2 — Correct replay loading and prefix semantics

**Files:** `.agent/tools/replay.py`  
**Operation:** targeted diff.

- Parse JSONL line by line.
- Ignore only a malformed final non-empty line.
- Fail on a malformed earlier line with file and line number.
- Keep output deterministic: use ledger `ts`; never add wall-clock time.
- Change `--step N` to a prefix filter (`seq <= N`).

### Task 4.3 — Implement message derivation

**Files:** `.agent/tools/replay.py`, `.agent/tools/hydrator.py` or a small shared
message module if needed  
**Operation:** targeted diff/add.

Define a minimal `Message` value with `role` and `content`. Map:

- `user_input` -> user message.
- `text` -> assistant message.
- `tool_result` -> tool message.

Do not make `route_decision`, `thinking`, or `turn_end` model-visible. Compare the
result with the canonical hydrator/history builder rather than maintaining a
second unrelated interpretation.

### Task 4.4 — Add `wa replay` and TypeScript parity

**Files:** `.agent/tools/wa.py`, `src/replay.ts`, `src/cli.ts`, `src/replay.md`  
**Operation:** add/modify.

Commands:

```bash
python3 .agent/tools/wa.py replay <run-id>
python3 .agent/tools/wa.py replay <run-id> --step 5
python3 .agent/tools/wa.py replay <run-id> --json
python3 .agent/tools/wa.py replay <run-id> --expand
node dist/src/cli.js replay <run-id>
```

### Task 4.5 — Phase 4 gate

```bash
python3 -m unittest discover -s .agent/tools -p '*_gates_test.py' -v
python3 .agent/tools/wa.py replay <run-id> --json
python3 .agent/tools/wa.py replay <run-id> --step 5
python3 .agent/tools/verify.py --fixtures
npm run typecheck
npm test
```

**Commit:** `feat(cli): add session replay and message derivation`

Stop and report the gate.

Continue with [Part 4 — Final gate and risks](2026-12-02-mcp-hooks-replay-conformance-part-4.md).
