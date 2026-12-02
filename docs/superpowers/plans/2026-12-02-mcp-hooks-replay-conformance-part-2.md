# APS-FEATURES-001 conformance plan — Part 2

## Phase 1 — MCP server conformance

### Task 1.1 — Write failing server conformance tests

**Files:** `.agent/tools/feature_gates_test.py`  
**Operation:** targeted diff.

Tests must prove:

- `tools/list` returns exactly `route_decision`, `loop_detect`, `memory_query`,
  `ledger_read`.
- `initialize` returns protocol version, capabilities, and server info.
- `route_decision` returns the same decision object as `router.route()`.
- `loop_detect` accepts `session_id` and returns the persisted signal or `null`.
- `memory_query` validates tier and returns memory entries.
- `ledger_read` validates `run_id` and `limit`.
- Unknown tool/method returns the correct JSON-RPC error code.
- Parse failure returns a JSON-RPC parse error without crashing the server.

Run:

```bash
python3 -m unittest .agent/tools/feature_gates_test.py -v
```

Expected before implementation: new assertions fail for the confirmed gaps.

### Task 1.2 — Implement `memory_query`

**Files:** `.agent/tools/memory.py`, `.agent/tools/mcp_server.py`  
**Operation:** add then modify.

Use the existing `.agent/memory/{working,episodic,semantic}` contract. Query only
inside `.agent/memory`; never accept paths or glob patterns from the request.
Return stable entries containing tier, path, and searchable text/metadata.

### Task 1.3 — Align server tool contracts

**Files:** `.agent/tools/mcp_server.py`, `.agent/tools/loop_detector.py` if needed  
**Operation:** targeted diff.

- `route_decision`: `content[0].text` contains a JSON object, not a JSON-encoded
  string.
- `loop_detect`: accept `session_id`; read persisted turns or derive the same
  inputs the loop detector already consumes. Keep backward compatibility only
  if a test documents it.
- `ledger_read`: default limit 10 and validate positive integer bounds.
- Log only to stderr; stdout remains the wire.

### Task 1.4 — Add the Python `wa mcp serve` dispatcher

**Files:** `.agent/tools/wa.py`  
**Operation:** add.

Command:

```bash
python3 .agent/tools/wa.py mcp serve --transport stdio
```

The command must delegate to the same server handler used by direct execution.
A non-stdio transport must fail explicitly rather than silently fall back.

### Task 1.5 — Add TypeScript server parity

**Files:** `src/mcp-server.ts`, `src/shared/types.ts`, `src/cli.ts`,
`src/mcp-server.md`  
**Operation:** add/modify.

Mirror methods, schemas, tool names, ordering, error codes, and output shapes.
Expose `mcp serve` through `node dist/src/cli.js mcp serve --transport stdio`.

### Task 1.6 — Phase 1 gate

```bash
python3 -m unittest discover -s .agent/tools -p '*_gates_test.py' -v
python3 .agent/tools/wa.py mcp serve --transport stdio < /tmp/mcp-initialize.jsonl
npm run typecheck
npm test
```

Local stdlib conformance must pass. Inspector check, when the Inspector package
is available through an approved environment:

```bash
npx @modelcontextprotocol/inspector --cli python3 .agent/tools/mcp_server.py --method tools/list
```

Also compare:

```bash
python3 .agent/tools/router.py "skill: rebuild-file"
```

with the `route_decision` MCP result for the same input.

**Commit:** `feat(mcp): conform stdlib server to four-tool contract`

Stop and report the gate. Do not start Phase 2 without approval.

## Phase 2 — MCP client and routing

### Task 2.1 — Write failing client and routing tests

**Files:** `.agent/tools/feature_gates_test.py`  
**Operation:** targeted diff.

Tests must prove:

- Client sends `initialize` before `tools/list` and `tools/call`.
- `list_tools()` and `call_tool()` work against a local fake stdio server.
- `wa mcp discover --server local` lists four tools.
- A matching external tool description produces an MCP candidate in the typed
  route decision.
- The selected tool call executes through the client and records a ledger event.
- Client errors and server exits produce non-zero CLI status with context.

### Task 2.2 — Implement initialize-aware client

**Files:** `.agent/tools/mcp_client.py`  
**Operation:** targeted diff.

Add one request path shared by stdio and HTTP clients. Start a stdio session with
`initialize`, validate the response, then expose `list_tools()` and
`call_tool()`. Ensure every process is closed on all paths.

### Task 2.3 — Add MCP candidate selection to the router

**Files:** `.agent/tools/router.py`, `.agent/tools/mcp_client.py`  
**Operation:** targeted diff.

Do not spawn every configured server on every route call. Use configured servers
only, load schemas once per process, and add the selected server/tool to
`RouteDecision.meta` using an additive key such as `mcp_tool`. Existing routing
fixture output and distribution must remain unchanged.

The feature document's substring matching is too broad. Prefer deterministic
token overlap with a documented minimum score. If no safe match exists, retain
the local route.

### Task 2.4 — Add `wa mcp discover` and call execution

**Files:** `.agent/tools/wa.py`, `.agent/core/executor.py` if MCP calls enter the
standard tool surface  
**Operation:** add/modify.

Commands:

```bash
python3 .agent/tools/wa.py mcp discover --server local
python3 .agent/tools/wa.py mcp call --server local --tool route_decision \
  --args '{"task_description":"skill: rebuild-file"}'
```

Ledger events must include the selected server and tool without leaking secret
arguments or unrelated process output.

### Task 2.5 — Add TypeScript client and router parity

**Files:** `src/mcp-client.ts`, `src/router.ts`, `src/cli.ts`, sidecars  
**Operation:** add/modify.

Mirror the Python client contract and route metadata. Preserve the existing
routing fixture golden byte-for-byte.

### Task 2.6 — Phase 2 gate

```bash
python3 -m unittest discover -s .agent/tools -p '*_gates_test.py' -v
python3 .agent/tools/wa.py mcp discover --server local
python3 .agent/tools/wa.py mcp call --server local --tool route_decision \
  --args '{"task_description":"skill: rebuild-file"}'
npm run typecheck
npm test
npm run router:parity
```

**Commit:** `feat(mcp): add initialize-aware discovery and typed routing`

Stop and report the gate. Do not start Phase 3 without approval.
