# mcp-tools.ts

MCP tool implementations split out of mcp-server.ts in the 2026-12-05
hardening pass: the server stays pure protocol; this module owns the tool
adapters (route, loop, memory, ledger) and the bounded-response caps.

## Invariants

1. `memoryQuery` never returns more than `MAX_ENTRIES` (50) entries and
   truncates any entry above `MAX_ENTRY_CHARS` (10 000 chars) with an
   explicit `[truncated]` marker — parity with `.agent/tools/memory.py`.
2. Invalid tool input (unknown tool/tier, non-positive `limit`) throws
   `McpInputError`, which the server maps to JSON-RPC -32602; any other
   fault maps to -32603 so a tool error cannot end the stdio session.
3. Memory and ledger roots are fixed under `.agent/` — never caller-supplied.

## Consumers

- `src/mcp-server.ts` (protocol + dispatch + error mapping)
- `tests/ts/mcp-server.test.ts` (contract), `tests/ts/mcp-client.test.ts`
  (round-trip against the Python server)
