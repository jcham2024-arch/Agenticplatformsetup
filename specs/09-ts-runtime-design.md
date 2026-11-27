# Spec 09 — TypeScript runtime design (P6 migration; revised by WA-APS-001)

Design for the P6 TypeScript core, borrowing from seven TS agent systems: Mastra,
VoltAgent, Vercel AI SDK, OpenAI Agents SDK JS, Inngest AgentKit, LangGraph.js, Claude
Agent SDK TS. Principle: **everything collapses into files + a small TS core** — nothing
here requires their runtimes (server workflows, vector stores, platform consoles are
explicitly out of scope).

> **P6-alt precedence (WA-APS-001 Flaw 1 fix):** the DEFAULT runtime is the Python
> stdlib runtime (spec 15, P6-alt). This TypeScript runtime is a MIGRATION built
> only when node/tsc are verified on device, and MUST be byte-identical to P6-alt
> on every fixture. TS is never a prerequisite for the framework to function.

## Collapse map

| Borrowed | Source | Lands in | Runtime needed? |
|---|---|---|---|
| Agent descriptor | Mastra, VoltAgent, Claude SDK | registry/agents.json | no |
| Zod tool contract + hooks | VoltAgent, Vercel, Mastra | src/ tool registry | no |
| stopWhen + step caps, prepareStep gate | Vercel AI SDK | src/ tool loop | no |
| Interrupt/resume gates (gate.json) | LangGraph.js | runs/<task>/ + src/cli | no |
| Durable steps via WAL records | Inngest AgentKit | session log + src/ | no |
| Guardrails (tripwire) | OpenAI Agents SDK | contracts/ + src/ | no |
| Typed handoffs + inputFilter | OpenAI Agents SDK | core/protocol.md + src | no |
| Subagent isolation | Claude SDK, LangGraph subgraphs | taskmaster dispatch | no |
| Hook registry + permission order | Claude SDK | src/ hooks | no |
| Compaction at boundaries | Claude SDK Pre/PostCompact | spec 06 §context budget | no |
| Evals (dataset/scorer/experiment) | Mastra, VoltAgent | benchmarks/ | no |
| Trace spans | Mastra, VoltAgent | session log entries | no (console UI out of scope) |

## Agent descriptor (registry/agents.json)

```json
{"id": "taskmaster", "name": "Taskmaster",
 "instructions": "../profiles/taskmaster.md",
 "model": "tier-2", "tools": ["read", "edit", "journal"],
 "disallowedTools": ["delete"], "mcp": [], "maxTurns": 20, "memory": "project"}
```

- `instructions` points at a profile markdown file — never inline prompts.
- `model` is a tier string resolved via registry/models.json (provider-agnostic,
  Vercel-style); swap by config, not code.
- role-factory/ instantiates: load, validate against a Zod schema, bind tools by
  allowlist (spec 06 granularity). Claude SDK subagent fields (description, prompt,
  tools, disallowedTools, model, maxTurns, memory) informed this shape.

## Tool contract (src/)

```ts
tool({
  id, description,
  inputSchema: z.object({ ... }), outputSchema: z.object({ ... }).optional(),
  execute: async (input, ctx) => result,
})
```

- One Zod schema is both the model contract and runtime validation. Malformed input =
  error with next_actions; never a silent pass-through.
- `ctx` carries workspace paths, abortSignal, trace span id.
- Tool hooks onStart/onEnd/onToolError (VoltAgent) emit observation-contract events
  (spec 06) into the session log.
- No catch-all tool; micro-tools for delete / rebuild-overwrite (spec 06).

## Tool loop + stop conditions (Vercel AI SDK)

- `stopWhen` registry: `stepCount(n)` (default cap 20), `toolCalled(name)`, custom
  predicate over completed steps.
- Every run result records `stoppedBy ∈ {step-cap, stop-condition, approval, error}`
  in the session log.
- `prepareStep`-style gate before each step: config/routing.json (composition root) may
  swap model tier, restrict tools, or prune context.

## Gates = interrupts (LangGraph semantics, file-based)

- A gate (SCOPE-LOCK, APPROVAL, ESCALATION) persists `.agent/runs/<task-id>/gate.json`:
  `{stage, payload, responseSchema, createdAt}`. The run blocks; a host/CLI watches for
  `.agent/runs/<task-id>/resume.json`. Resume value is validated against responseSchema
  (Zod) before the run continues. Gate files are durable (survive restart), tiny, and
  removed only after FINAL-REPORT.
- Stages are idempotent: on resume a stage re-runs from its top; completed steps are
  skipped via WAL records (next section). LangGraph lesson: pre-interrupt code re-runs,
  so gates must tolerate replay.
- Message payloads (spec 04) are typed Zod schemas in src/domain/messages.ts, each with
  an inputFilter policy: which parts of session history the receiving role sees
  (OpenAI handoff semantics; `transfer_to_<role>` stays conceptualizer↔taskmaster only).

## Durable steps on WAL records (Inngest semantics, file-based)

- Every executed step appends to the session log: `{stepId, status, result|error, ts}`.
- Crash/retry recovery: re-run the stage, skip steps with success records, re-run torn
  tails. `step.waitForEvent` (human approval) maps to the gate file above — a host polls
  instead of a durable engine suspending.
- Split of concerns (validated by Claude SDK docs: sessions persist conversation, files
  need file checkpointing): conversation → logs/sessions/, file state → diff-log.jsonl
  (spec 03). Run-state WAL = session log; file-state WAL = diff log.

## Guardrails (OpenAI SDK semantics)

- A guardrail is a contract-file rule evaluated at a boundary; returns
  `{tripwireTriggered, outputInfo}`. Blocking (default, before mutation) or parallel
  (input checks alongside planning).
- A tripped guardrail halts the run and produces an ESCALATION with options (spec 04).
- Initial set: edit-protocol (mutation without journal entry → trip), scope (action
  outside active SCOPE-LOCK → trip), secrets (content matching .env keys → trip).

## Hook registry + permission order (Claude SDK pattern)

Checked in order at the tool boundary:

1. PreToolUse hooks — edit-protocol check before any mutation; may veto with reason.
2. Deny rules — hard-blocked tools/paths.
3. Ask rules — route to the APPROVAL gate (runs/<task>/gate.json).
4. Permission mode — from config/routing.json.
5. Allow rules.

PostToolUse audits; Stop hook flushes run state before exit. Hooks are TS callbacks in
a registry file (src/); shell/HTTP/MCP hook hosts are NOT ported (runtime-bound). Lesson
from Claude SDK: hard denies live outside the callback, so they survive a buggy core.

## Compaction protocol (Claude SDK Pre/PostCompact)

Stage transitions are compaction points: archive the stage's session-log tail to
`logs/sessions/`, write a summary entry, snapshot state; the next stage loads the
summary, never the raw log. Never delete — append-only holds (constitution rule 11).

## Observability + evals (Mastra / VoltAgent)

- Trace envelope = the observation contract (spec 06): one span per tool/step with
  input/output/error, appended to the session log. Optional JSON export for a future
  console; VoltOps/Mastra Studio are server-bound and out of scope.
- benchmarks/ gains the dataset/scorer/experiment shape: datasets = versioned task
  files; scorers = deterministic checks; experiments = run + score + compare, recorded
  in metrics.jsonl. Offline, no LLM judge required for the initial set.

## Invariants

1. No dependency on Mastra/VoltAgent/Vercel/OpenAI/Inngest/LangGraph/Anthropic runtimes.
2. All durable state is files under runs/ (gates), logs/ (WALs), state/ (snapshots).
3. Every borrowed mechanism degrades to "file + TS function" — if it cannot, it does not
   enter the framework.
