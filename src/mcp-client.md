# mcp-client.md — sidecar for src/mcp-client.ts

## Purpose

TypeScript twin of `.agent/tools/mcp_client.py` and
`router.route_with_mcp()`. Implements an initialize-aware stdio MCP client and
deterministic MCP route candidate selection.

## Contract

- `initialize` precedes `tools/list` and `tools/call`.
- `listTools()` returns MCP tool descriptors.
- `callTool()` returns the first text content value.
- `routeWithMcp(query, tools, entries?)` preserves the local `RouteDecision` and
  adds `meta.mcp_tool = {server, tool}` only after two-token description overlap
  and a score of at least 0.5.
- The local route and routing fixture golden remain unchanged.

## Invariants

- Zero runtime dependencies.
- stdout belongs to the server protocol; diagnostics are not mixed into it.
- Failed requests reject with context instead of hanging.
