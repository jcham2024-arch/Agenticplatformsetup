/**
 * mcp-server.ts — TypeScript MCP server twin (APS-FEATURES-001 Phase 1).
 * Protocol 2026-07-28. Newline-delimited JSON-RPC 2.0 over stdio.
 * Sidecar: mcp-server.md.
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { route } from "./router.js";

export const MCP_PROTOCOL_VERSION = "2026-07-28";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const MEMORY_ROOT = join(ROOT, ".agent", "memory");
const LEDGER = join(ROOT, ".agent", "ledger", "events.jsonl");

export interface McpTool {
  name: string;
  description: string;
  inputSchema: Record<string, unknown>;
}

export const MCP_TOOLS: readonly McpTool[] = [
  {
    name: "route_decision",
    description: "Classify a task; return the typed RouteDecision payload.",
    inputSchema: {
      type: "object", required: ["task_description"],
      properties: { task_description: { type: "string" } },
    },
  },
  {
    name: "loop_detect",
    description: "Return the persisted loop signal for a session, or null.",
    inputSchema: {
      type: "object", required: ["session_id"],
      properties: { session_id: { type: "string" } },
    },
  },
  {
    name: "memory_query",
    description: "Query working, episodic, or semantic memory.",
    inputSchema: {
      type: "object", required: ["tier", "query"],
      properties: {
        tier: { type: "string", enum: ["working", "episodic", "semantic"] },
        query: { type: "string" },
      },
    },
  },
  {
    name: "ledger_read",
    description: "Read the last N ledger events for a run.",
    inputSchema: {
      type: "object", required: ["run_id"],
      properties: { run_id: { type: "string" }, limit: { type: "integer", default: 10 } },
    },
  },
];

export function listMcpTools(): McpTool[] {
  return MCP_TOOLS.map((tool) => ({ ...tool }));
}

function ledgerEvents(): Array<Record<string, unknown>> {
  if (!existsSync(LEDGER)) return [];
  return readFileSync(LEDGER, "utf8").split("\n").flatMap((line) => {
    if (!line.trim()) return [];
    try { return [JSON.parse(line) as Record<string, unknown>]; }
    catch { return []; }
  });
}

function memoryQuery(tier: string, query: string): Array<Record<string, unknown>> {
  if (!["working", "episodic", "semantic"].includes(tier)) {
    throw new Error(`unknown memory tier: ${tier}`);
  }
  const root = join(MEMORY_ROOT, tier);
  if (!existsSync(root)) return [];
  const needle = query.toLocaleLowerCase();
  const entries: Array<Record<string, unknown>> = [];
  for (const path of listFiles(root).sort()) {
    const content = readFileSync(path, "utf8");
    if (needle && !content.toLocaleLowerCase().includes(needle)) continue;
    entries.push({
      tier,
      path: path.slice(MEMORY_ROOT.length + 1).replaceAll("\\", "/"),
      content,
    });
  }
  return entries;
}

function listFiles(root: string): string[] {
  const found: string[] = [];
  for (const entry of readdirSync(root, { withFileTypes: true })) {
    const path = join(root, entry.name);
    if (entry.isDirectory()) found.push(...listFiles(path));
    else if (entry.isFile()) found.push(path);
  }
  return found;
}

function dispatch(name: string, args: Record<string, unknown>): unknown {
  if (name === "route_decision") {
    const decision = route(String(args.task_description ?? ""));
    return {
      tier: decision.tier, rule_id: decision.ruleId, route: decision.route,
      confidence: Math.round(decision.confidence * 1000) / 1000,
      tokens: decision.tokens,
      ambiguous: decision.ambiguous, meta: decision.meta,
    };
  }
  if (name === "loop_detect") {
    const session = String(args.session_id ?? "");
    const events = ledgerEvents().filter((event) =>
      event.run_id === session && event.type === "loop_signal");
    if (!events.length) return null;
    const payload = events[events.length - 1].payload;
    return payload && typeof payload === "object" && !Array.isArray(payload)
      ? payload : null;
  }
  if (name === "memory_query") {
    return memoryQuery(String(args.tier ?? ""), String(args.query ?? ""));
  }
  if (name === "ledger_read") {
    const rawLimit = args.limit ?? 10;
    if (typeof rawLimit !== "number" || !Number.isInteger(rawLimit) || rawLimit <= 0) {
      throw new Error("limit must be a positive integer");
    }
    const limit = rawLimit;
    const found = ledgerEvents().filter((event) => event.run_id === String(args.run_id ?? ""));
    return found.slice(-limit);
  }
  throw new Error(`unknown tool: ${name}`);
}

function result(id: unknown, value: unknown): string {
  return JSON.stringify({ jsonrpc: "2.0", id, result: value });
}

function error(id: unknown, code: number, message: string): string {
  return JSON.stringify({ jsonrpc: "2.0", id, error: { code, message } });
}

export function handleMcpMessage(msg: Record<string, unknown>): string | null {
  const method = String(msg.method ?? "");
  const id = msg.id;
  if (id === undefined || id === null) return null;
  const params = (msg.params ?? {}) as Record<string, unknown>;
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
      const value = dispatch(String(params.name ?? ""),
        (params.arguments ?? {}) as Record<string, unknown>);
      return result(id, { content: [{ type: "text", text: JSON.stringify(value) }] });
    } catch (exc) {
      const message = exc instanceof Error ? exc.message : String(exc);
      return error(id, -32602, message);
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
