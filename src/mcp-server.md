# mcp-server.md — sidecar for src/mcp-server.ts

## Purpose

TypeScript twin of `.agent/tools/mcp_server.py`. Implements MCP protocol
`2026-07-28` over newline-delimited JSON-RPC 2.0 on stdio. Since the
2026-12-05 hardening pass this file is pure protocol; tool implementations
and the bounded-response caps live in `mcp-tools.ts` (sidecar: mcp-tools.md).

## Contract

- Methods: `initialize`, `ping`, `tools/list`, `tools/call`.
- Tool order: `route_decision`, `loop_detect`, `memory_query`, `ledger_read`.
- Tool results use MCP text content whose text is canonical JSON for the value.
- Unknown method: `-32601`; invalid tool or arguments: `-32602`.
- `loop_detect` reads persisted `loop_signal` events by `session_id`; no signal
  means `null`.
- `memory_query` is restricted to `.agent/memory/{working,episodic,semantic}`.

## Invariants

- stdout is the wire; diagnostics never enter stdout.
- No runtime dependencies and no network transport.
- Python and TypeScript tool names, order, schemas, and errors stay aligned.
