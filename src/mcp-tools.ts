/**
 * mcp-tools.ts — MCP tool implementations (route, loop, memory, ledger).
 *
 * Split from mcp-server.ts (hardening pass): the server stays pure protocol
 * and under the 200-line cap; this module owns the tool adapters. Parity:
 * .agent/tools/mcp_server.py + memory.py. Sidecar: mcp-tools.md.
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { route } from "./router.js";

const ROOT = fileURLToPath(new URL("../../", import.meta.url));
const MEMORY_ROOT = join(ROOT, ".agent", "memory");
const LEDGER = join(ROOT, ".agent", "ledger", "events.jsonl");

// Result-bounded (not scan-bounded): the cap limits the returned list; with a
// rare needle a big tier is still fully scanned. Parity: .agent/tools/memory.py.
const MAX_ENTRIES = 50;
const MAX_ENTRY_CHARS = 10000;

export interface McpTool {
  name: string;
  description: string;
  inputSchema: Record<string, unknown>;
}

/** Bad tool input (unknown tier/tool, bad limit): JSON-RPC -32602. */
export class McpInputError extends Error {}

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

function listFiles(root: string): string[] {
  const found: string[] = [];
  for (const entry of readdirSync(root, { withFileTypes: true })) {
    const path = join(root, entry.name);
    if (entry.isDirectory()) found.push(...listFiles(path));
    else if (entry.isFile()) found.push(path);
  }
  return found;
}

export function memoryQuery(
  tier: string,
  query: string,
  root: string = MEMORY_ROOT,
): Array<Record<string, unknown>> {
  if (!["working", "episodic", "semantic"].includes(tier)) {
    throw new McpInputError(`unknown memory tier: ${tier}`);
  }
  const tierRoot = join(root, tier);
  if (!existsSync(tierRoot)) return [];
  const needle = query.toLocaleLowerCase();
  const entries: Array<Record<string, unknown>> = [];
  for (const path of listFiles(tierRoot).sort()) {
    if (entries.length >= MAX_ENTRIES) break; // cap: bounded work + result
    const content = readFileSync(path, "utf8");
    if (needle && !content.toLocaleLowerCase().includes(needle)) continue;
    entries.push({
      tier,
      path: path.slice(root.length + 1).replaceAll("\\", "/"),
      content: content.length > MAX_ENTRY_CHARS
        ? content.slice(0, MAX_ENTRY_CHARS) + "\u2026[truncated]"
        : content,
    });
  }
  return entries;
}

/** Required string field; throws McpInputError (-32602) when missing. */
function requiredString(args: Record<string, unknown>, name: string): string {
  const value = args[name];
  if (typeof value !== "string" || value === "") {
    throw new McpInputError(`${name} must be a non-empty string`);
  }
  return value;
}

/** Adapter table: tool name -> implementation over the framework runtime. */
export function dispatch(name: string, args: Record<string, unknown>): unknown {
  if (name === "route_decision") {
    const decision = route(requiredString(args, "task_description"));
    return {
      tier: decision.tier, rule_id: decision.ruleId, route: decision.route,
      confidence: Math.round(decision.confidence * 1000) / 1000,
      tokens: decision.tokens,
      ambiguous: decision.ambiguous, meta: decision.meta,
    };
  }
  if (name === "loop_detect") {
    const session = requiredString(args, "session_id");
    const events = ledgerEvents().filter((event) =>
      event.run_id === session && event.type === "loop_signal");
    if (!events.length) return null;
    const payload = events[events.length - 1].payload;
    return payload && typeof payload === "object" && !Array.isArray(payload)
      ? payload : null;
  }
  if (name === "memory_query") {
    const tier = requiredString(args, "tier");
    const query = args.query;
    if (typeof query !== "string") {
      throw new McpInputError("query must be a string");
    }
    return memoryQuery(tier, query);
  }
  if (name === "ledger_read") {
    const rawLimit = args.limit ?? 10;
    if (typeof rawLimit !== "number" || !Number.isInteger(rawLimit) || rawLimit <= 0) {
      throw new McpInputError("limit must be a positive integer");
    }
    const found = ledgerEvents().filter((event) =>
      event.run_id === requiredString(args, "run_id"));
    return found.slice(-rawLimit);
  }
  throw new McpInputError(`unknown tool: ${name}`);
}
