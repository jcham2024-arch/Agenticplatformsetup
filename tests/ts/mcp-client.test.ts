/** mcp-client.test.ts — Phase 2 MCP client and routing parity. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync } from "node:fs";
import path from "node:path";

import {
  McpClient,
  parseMessage,
  routeWithMcp,
  type McpTool,
} from "../../src/mcp-client.js";

test("parseMessage: malformed and non-object lines are skipped, not fatal", () => {
  assert.equal(parseMessage("not json"), null);
  assert.equal(parseMessage("42"), null);
  assert.equal(parseMessage('{"id":1,"result":{}}')?.id, 1);
});

function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

const serverCommand = ["python3", path.join(
  repoRoot(), ".agent", "tools", "mcp_server.py")];

test("initialize-aware client lists tools", async () => {
  const client = new McpClient(serverCommand);
  try {
    const tools = await client.listTools();
    assert.deepEqual(tools.map((tool) => tool.name), [
      "route_decision", "loop_detect", "memory_query", "ledger_read",
    ]);
  } finally {
    await client.close();
  }
});

test("initialize-aware client calls tools", async () => {
  const client = new McpClient(serverCommand);
  try {
    const text = await client.callTool(
      "route_decision", { task_description: "skill: rebuild-file" });
    assert.equal(JSON.parse(text).route, "DIRECT");
  } finally {
    await client.close();
  }
});

test("the node CLI stdio server completes initialize + tools/list (serve must not exit)", async () => {
  // Regression: `mcp serve` returned 0, so cli.ts called process.exit(0)
  // before any stdin was read — the TS server could never serve.
  const client = new McpClient([
    "node", path.join(repoRoot(), "dist", "src", "cli.js"),
    "mcp", "serve", "--transport", "stdio",
  ]);
  try {
    await client.initialize();
    const tools = await client.listTools();
    assert.ok(tools.length > 0);
    assert.deepEqual(tools.map((t) => t.name), [
      "route_decision", "loop_detect", "memory_query", "ledger_read",
    ]);
  } finally {
    await client.close();
  }
});

test("a wedged server times out instead of hanging the session", async () => {
  const client = new McpClient(
    ["python3", "-c", "import time; time.sleep(30)"], 150);
  try {
    await assert.rejects(
      () => client.listTools(),
      /timed out/);
  } finally {
    await client.close();
  }
});

test("routeWithMcp adds typed tool metadata", () => {
  const tools: McpTool[] = [{
    name: "weather_lookup",
    description: "Get the current weather forecast for a city",
  }];
  const decision = routeWithMcp(
    "please get the current weather forecast for Seattle", tools);
  assert.deepEqual(decision.meta.mcp_tool, {
    server: "local", tool: "weather_lookup",
  });
});

test("routeWithMcp keeps local route without a safe match", () => {
  const tools: McpTool[] = [{
    name: "weather_lookup",
    description: "Get the current weather forecast for a city",
  }];
  const decision = routeWithMcp("fix the lint errors", tools);
  assert.equal(decision.meta.mcp_tool, undefined);
});
