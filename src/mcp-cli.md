# mcp-cli.md — sidecar for src/mcp-cli.ts

## Purpose

MCP CLI dispatch for `serve`, `discover`, and `call`. The Python twin is
`.agent/tools/wa.py mcp`.

## Contract

- `serve --transport stdio` starts the MCP server and keeps stdin open.
- `serve` does not call `process.exit`; `serveMcpStdio`'s stdin `close`
  listener owns `process.exit(0)` when stdin closes. The CLI returns
  `undefined` for this case so the dispatcher skips its own exit call.
- `discover --server <name>` lists configured server tools.
- `call --server <name> --tool <name> --args <json>` calls one tool.
- Calls record server, tool, and result in the ledger; arguments are excluded.
- Unknown servers, tools, actions, and transports return explicit non-zero exits.

## Invariants

- Zero runtime dependencies.
- The configured server name is preserved in route metadata and ledger events.
- The MCP client owns process lifecycle; this module owns CLI parsing.
