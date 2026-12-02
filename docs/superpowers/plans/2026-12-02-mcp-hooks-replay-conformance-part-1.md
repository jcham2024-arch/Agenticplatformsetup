# APS-FEATURES-001 conformance plan — Part 1

**Date:** 2026-12-02  
**Workspace:** AGENT (`/storage/emulated/0/AGENT`)  
**Status:** Plan only — implementation requires explicit approval.  
**Governing protocol:** [RUN-PROTOCOL.md](../../RUN-PROTOCOL.md)

Read in order:

1. [Scope and current-state audit](2026-12-02-mcp-hooks-replay-conformance-part-1.md)
2. [Phases 1 and 2](2026-12-02-mcp-hooks-replay-conformance-part-2.md)
3. [Phases 3 and 4, final gate, risks](2026-12-02-mcp-hooks-replay-conformance-part-3.md)

## SCOPE-LOCK

### Objective

Bring the current NEXT-001 feature layer into conformance with
`MCP-AND-MEDIUM-TERM-FEATURES.md` without adding runtime dependencies, weakening
tests, or starting the next phase before the current gate passes.

### Constraints

- Python 3.11+ standard library only; TypeScript has zero runtime dependencies.
- Phase order: MCP server, MCP client/routing, hooks, replay.
- Existing files change by targeted diff or append only.
- Every mutation gets a `.agent/logs/diff-log.jsonl` entry.
- Every source file stays at or below 200 lines; every source file over 40 lines
  gets a sidecar; `CONTEXT.md` updates in the same change.
- No suppression, threshold lowering, test deletion, or dependency expansion.
- One feature per commit; run and report each phase gate before proceeding.
- The MCP Inspector is an optional external conformance check because this
  environment has `npm`/`npx` but the repository has no Inspector dependency and
  the project remains offline-first. The local stdlib conformance harness is
  mandatory; Inspector may run separately when network/package access is
  approved.

### Out of scope

- Official MCP SDK adapter, OAuth, Streamable HTTP server transport.
- Paid extensions, P7 paid side, model tier assignment, skill library content.
- New external MCP servers or dependency installation.
- Refactoring unrelated existing runtime code.

### Approvals required

- Approval of this plan before implementation.
- Separate approval after each phase gate, per RUN-PROTOCOL.md §2.3.

## Current-state audit

The repository already contains partial implementations of all four phases:

- Python MCP server: `.agent/tools/mcp_server.py`.
- Python MCP client: `.agent/tools/mcp_client.py`.
- MCP config: `.agent/config/mcp.json`.
- Hooks: `.agent/core/hooks.py`, `.agent/core/hook_bridge.py`,
  `.agent/core/executor.py`, `.agent/config/hooks.json`.
- Replay: `.agent/tools/replay.py`.
- Existing feature gates: `.agent/tools/feature_gates_test.py`,
  `.agent/tools/ptc_hooks_gates_test.py`, `.agent/tools/ui_gates_test.py`.

The work below is a conformance repair, not a greenfield build.

### Confirmed gaps

1. **MCP server:** exposes three tools, not four. `memory_query` is absent.
2. **MCP server:** `loop_detect` accepts `turns`, while APS-FEATURES-001 requires
   `session_id`.
3. **MCP server:** output is a JSON string inside `content[0].text`; the planned
   route output is a JSON object in that field.
4. **MCP server:** parse errors use JSON-RPC id `null`; strict conformance needs
   explicit protocol tests and a documented error-response policy.
5. **MCP client:** `McpStdioClient` does not send `initialize` before
   `tools/list`; the reference client does.
6. **MCP client:** the `McpClient` shape from the feature document is absent;
   current API is `McpStdioClient` / `McpHttpClient`.
7. **MCP router integration:** absent. Neither Python nor TS routing emits an
   MCP tool selection.
8. **MCP CLI:** `wa mcp serve` and `wa mcp discover` are absent. The repository
   has Python tool scripts and a TypeScript CLI, but no `wa` dispatcher.
9. **TypeScript parity:** no MCP server/client, hooks, or replay implementation
   exists under `src/`.
10. **Hooks:** config shape differs from the feature document. Current hooks are
    a flat list; the document specifies event keys with matcher groups and
    nested handler arrays.
11. **Hooks:** only `allow`, `ask`, `deny` are accepted. `defer` is absent, and
    precedence is `deny > ask > allow`, not `deny > defer > ask > allow`.
12. **Hooks:** only command handlers are supported. HTTP handlers are absent.
13. **Hooks:** `PostToolUse` and `PostToolUseFailure` are absent, as is
    `updatedToolOutput`.
14. **Hooks:** the executor journals `hook_denied`, not `HookDenied`.
15. **Replay:** `--step N` prints only the exact matching event. APS-FEATURES-001
    requires all events with `seq <= N`.
16. **Replay:** `derive_messages()` is absent; no parity proof exists against
    hydration/message assembly.
17. **Replay:** truncated lines are skipped, but not only a truncated trailing
    line. Malformed middle lines are silently ignored.
18. **CLI:** no `wa` entrypoint exists, so the specified command surface cannot
    run literally.
19. **Inspector:** `npm` and `npx` are present, but the repository has no
    Inspector dependency and the project is offline-first. Inspector may require
    separate package/network approval; it is not a local offline gate.

## Planned file structure

| File | Operation | Responsibility |
|---|---|---|
| `.agent/tools/mcp_server.py` | modify | Four-tool stdlib server; strict request/error handling |
| `.agent/tools/mcp_client.py` | modify | Initialize-aware client; shared stdio/HTTP request behavior |
| `.agent/tools/memory.py` | add | Read-only tiered memory query used by MCP server |
| `.agent/tools/router.py` | modify | Optional MCP tool candidate selection in typed route metadata |
| `.agent/core/hooks.py` | modify | Event-keyed hook config, four decisions, command/HTTP handlers, output rewriting |
| `.agent/core/hook_bridge.py` | modify | Event payloads and lifecycle orchestration |
| `.agent/core/executor.py` | modify | Pre/Post/failure hook points and canonical ledger event names |
| `.agent/tools/replay.py` | modify | Prefix `--step`, strict trailing-line tolerance, message derivation |
| `.agent/tools/wa.py` | add | Python `wa` dispatcher: `mcp serve`, `mcp discover`, `replay` |
| `src/mcp-server.ts` | add | TypeScript MCP server twin |
| `src/mcp-client.ts` | add | TypeScript MCP client twin |
| `src/hooks.ts` | add | TypeScript hook registry twin |
| `src/replay.ts` | add | TypeScript replay/message-derivation twin |
| `src/cli.ts` | modify | TypeScript `mcp` and `replay` subcommands |
| `src/shared/types.ts` | modify | Shared MCP/hook/replay contracts |
| `.agent/config/mcp.json` | modify | Schema plus local conformance server only |
| `.agent/config/hooks.json` | modify | Event-keyed, matcher-group schema |
| `.agent/tools/*_gates_test.py` | modify/add | Failing-first phase gates |
| `tests/ts/*.test.ts` | modify/add | TypeScript parity gates |
| `README.md`, `CONTEXT.md`, `CHANGELOG.md` | append/diff | Current command and contract documentation |
| `.agent/logs/diff-log.jsonl` | append | Mutation journal for every phase |
