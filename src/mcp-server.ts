/**
 * mcp-server.ts — TypeScript MCP server twin (APS-FEATURES-001 Phase 1).
 * Protocol 2026-07-28. Newline-delimited JSON-RPC 2.0 over stdio.
 *
 * Pure protocol: tool implementations live in mcp-tools.ts (split in the
 * hardening pass; this file stays under the 200-line cap). Sidecar: mcp-server.md.
 */
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { dispatch, listMcpTools, McpInputError } from "./mcp-tools.js";

export { listMcpTools } from "./mcp-tools.js";

export const MCP_PROTOCOL_VERSION = "2026-07-28";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));

function result(id: unknown, value: unknown): string {
  return JSON.stringify({ jsonrpc: "2.0", id, result: value });
}

function error(id: unknown, code: number, message: string): string {
  return JSON.stringify({ jsonrpc: "2.0", id, error: { code, message } });
}

export function handleMcpMessage(msg: Record<string, unknown>): string | null {
  if (msg === null || typeof msg !== "object" || Array.isArray(msg)) {
    return error(null, -32600, "invalid request");
  }
  const record = msg as Record<string, unknown>;
  if (record.jsonrpc !== "2.0") {
    return error(record.id ?? null, -32600, "invalid request");
  }
  const method = String(record.method ?? "");
  const id = record.id;
  // A notification has no id at all; "id": null is an invalid request.
  if (!("id" in record)) return null;
  if (id === null || id === undefined) {
    return error(null, -32600, "invalid request");
  }
  const params = (record.params ?? {}) as Record<string, unknown>;
  if (params === null || typeof params !== "object" || Array.isArray(params)) {
    return error(id, -32602, "params must be an object");
  }
  if (method === "initialize") {
    return result(id, {
      protocolVersion: MCP_PROTOCOL_VERSION,
      capabilities: { tools: {} },
      serverInfo: { name: "agenticplatformsetup", version: version() },
    });
  }
  if (method === "ping") return result(id, {});
  if (method === "tools/list") return result(id, { tools: listMcpTools() });
  if (method === "tools/call") {
    try {
      const args = (params.arguments ?? {}) as Record<string, unknown>;
      if (args === null || typeof args !== "object" || Array.isArray(args)) {
        return error(id, -32602, "arguments must be an object");
      }
      const value = dispatch(String(params.name ?? ""), args);
      return result(id, { content: [{ type: "text", text: JSON.stringify(value) }] });
    } catch (exc) {
      const message = exc instanceof Error ? exc.message : String(exc);
      // -32602 for bad input (parity with Python's TypeError/ValueError/KeyError
      // mapping); -32603 for anything else so a tool fault never ends the session.
      return error(id, exc instanceof McpInputError ? -32602 : -32603, message);
    }
  }
  return error(id, -32601, `method not found: ${method}`);
}

function version(): string {
  const path = join(ROOT, ".agent", "VERSION");
  return existsSync(path) ? readFileSync(path, "utf8").trim() : "unknown";
}

export function serveMcpStdio(): void {
  let buffer = "";
  const emit = (line: string): void => {
    if (!line.trim()) return;
    try {
      const output = handleMcpMessage(JSON.parse(line) as Record<string, unknown>);
      if (output !== null) process.stdout.write(output + "\n");
    } catch (exc) {
      process.stdout.write(error(null, -32700,
        `parse error: ${exc instanceof Error ? exc.message : String(exc)}`) + "\n");
    }
  };
  process.stdin.setEncoding("utf8");
  process.stdin.on("data", (chunk: string) => {
    buffer += chunk;
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";
    for (const line of lines) emit(line);
  });
  process.stdin.on("end", () => emit(buffer));
  process.stdin.on("close", () => process.exit(0));
  process.stdin.resume();
}
