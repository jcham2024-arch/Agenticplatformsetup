/**
 * mcp-server.test.ts — Phase 1 MCP server contract (APS-FEATURES-001).
 * RED first: src/mcp-server.ts is absent.
 */
import assert from "node:assert/strict";
import { test } from "node:test";

import {
  MCP_PROTOCOL_VERSION,
  handleMcpMessage,
  listMcpTools,
} from "../../src/mcp-server.js";
import { memoryQuery } from "../../src/mcp-tools.js";
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { route } from "../../src/router.js";

test("memory_query is capped at 50 entries even for a huge tier", () => {
  const root = mkdtempSync(path.join(tmpdir(), "mem-cap-"));
  const tier = path.join(root, "working");
  mkdirSync(tier, { recursive: true });
  for (let i = 0; i < 55; i += 1) writeFileSync(path.join(tier, `f${i}.md`), "x");
  const entries = memoryQuery("working", "", root);
  assert.equal(entries.length, 50);
});

test("initialize returns protocol, capabilities, and server info", () => {
  const response = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 1, method: "initialize",
  }) ?? "{}") as { result: { protocolVersion: string; capabilities: unknown } };
  assert.equal(response.result.protocolVersion, MCP_PROTOCOL_VERSION);
  assert.deepEqual(response.result.capabilities, { tools: {} });
});

test("tools/list returns four tools in contract order", () => {
  const names = listMcpTools().map((tool) => tool.name);
  assert.deepEqual(names, ["route_decision", "loop_detect", "memory_query", "ledger_read"]);
});

test("route_decision returns the typed router payload as a JSON object", () => {
  const response = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 2, method: "tools/call",
    params: { name: "route_decision", arguments: { task_description: "skill: rebuild-file" } },
  }) ?? "{}") as { result: { content: Array<{ text: string }> } };
  const payload = JSON.parse(response.result.content[0].text) as Record<string, unknown>;
  assert.equal(payload.tier, "rule");
  assert.equal(payload.route, "DIRECT");
});

test("memory_query rejects an unknown tier", () => {
  const response = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 3, method: "tools/call",
    params: { name: "memory_query", arguments: { tier: "other", query: "x" } },
  }) ?? "{}") as { error?: { code: number } };
  assert.equal(response.error?.code, -32602);
});

test("a missing required tool argument is invalid params, not a coerced empty string", () => {
  const response = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 6, method: "tools/call",
    params: { name: "route_decision", arguments: {} },
  }) ?? "{}") as { error?: { code: number } };
  assert.equal(response.error?.code, -32602);
});

test("a non-object message is an invalid request", () => {
  const response = JSON.parse(handleMcpMessage(null as never) ?? "{}") as {
    error?: { code: number };
  };
  assert.equal(response.error?.code, -32600);
});

test("a wrong or missing jsonrpc version is an invalid request", () => {
  for (const msg of [{ id: 7, method: "ping" }, { jsonrpc: "1.0", id: 8, method: "ping" }]) {
    const response = JSON.parse(handleMcpMessage(msg as never) ?? "{}") as {
      error?: { code: number };
    };
    assert.equal(response.error?.code, -32600);
  }
});

test("id null is an invalid request; a missing id is a notification", () => {
  const invalid = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: null, method: "ping",
  }) ?? "{}") as { error?: { code: number } };
  assert.equal(invalid.error?.code, -32600);
  assert.equal(handleMcpMessage({ jsonrpc: "2.0", method: "ping" } as never), null);
});

test("non-object params and arguments are invalid params", () => {
  const badParams = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 9, method: "tools/call", params: "nope",
  }) ?? "{}") as { error?: { code: number } };
  assert.equal(badParams.error?.code, -32602);
  const badArgs = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 10, method: "tools/call",
    params: { name: "route_decision", arguments: "nope" },
  }) ?? "{}") as { error?: { code: number } };
  assert.equal(badArgs.error?.code, -32602);
});

test("unknown method returns method-not-found", () => {
  const response = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 4, method: "unknown",
  }) ?? "{}") as { error?: { code: number } };
  assert.equal(response.error?.code, -32601);
});

test("unknown tool returns invalid params", () => {
  const response = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 5, method: "tools/call",
    params: { name: "missing", arguments: {} },
  }) ?? "{}") as { error?: { code: number } };
  assert.equal(response.error?.code, -32602);
});

test("ledger_read rejects a boolean limit", () => {
  const response = JSON.parse(handleMcpMessage({
    jsonrpc: "2.0", id: 6, method: "tools/call",
    params: { name: "ledger_read", arguments: { run_id: "x", limit: true } },
  }) ?? "{}") as { error?: { code: number } };
  assert.equal(response.error?.code, -32602);
});

test("router remains the source of the route payload", () => {
  assert.equal(route("skill: rebuild-file").route, "DIRECT");
});
