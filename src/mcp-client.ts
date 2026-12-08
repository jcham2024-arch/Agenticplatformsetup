/**
 * mcp-client.ts — initialize-aware MCP stdio client and route matching.
 * TypeScript twin of .agent/tools/mcp_client.py + router.route_with_mcp.
 * Sidecar: mcp-client.md.
 */
import { spawn, type ChildProcessWithoutNullStreams } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { route } from "./router.js";
import type { RouteDecision } from "./shared/types.js";

export const MCP_PROTOCOL_VERSION = "2026-07-28";
const ROOT = fileURLToPath(new URL("../../", import.meta.url));

function version(): string {
  const path = join(ROOT, ".agent", "VERSION");
  return existsSync(path) ? readFileSync(path, "utf8").trim() : "unknown";
}
export interface McpTool {
  name: string;
  description: string;
  inputSchema?: Record<string, unknown>;
  _server?: string;
}

interface McpMessage {
  id?: number;
  result?: unknown;
  error?: unknown;
}

/** Parse one JSON-RPC line; null when the line is not a JSON object. */
export function parseMessage(line: string): McpMessage | null {
  try {
    const parsed = JSON.parse(line) as McpMessage | null;
    return parsed && typeof parsed === "object" ? parsed : null;
  } catch { return null; } // one malformed server line must not end the session
}

export class McpClient {
  private readonly proc: ChildProcessWithoutNullStreams;
  private readonly requestTimeoutMs: number;
  private nextId = 0;
  private initialized = false;
  private buffer = "";
  private pending = new Map<number, (value: unknown) => void>();
  private failure: Error | null = null;
  constructor(command: string[], requestTimeoutMs = 30000) {
    this.requestTimeoutMs = requestTimeoutMs;
    this.proc = spawn(command[0], command.slice(1), {
      stdio: ["pipe", "pipe", "pipe"],
    });
    this.proc.stdout.setEncoding("utf8");
    this.proc.stdout.on("data", (chunk: string) => this.consume(chunk));
    this.proc.on("error", (error) => this.fail(error));
    this.proc.on("exit", (code) => {
      // A crash after initialize must reject the pending requests too — the
      // timeout would otherwise be the only way out.
      this.fail(new Error(`MCP server exited with ${code}`));
    });
  }

  private consume(chunk: string): void {
    this.buffer += chunk;
    const lines = this.buffer.split("\n");
    this.buffer = lines.pop() ?? "";
    for (const line of lines) {
      if (!line.trim()) continue;
      const message = parseMessage(line);
      if (!message) continue;
      const resolve = this.pending.get(message.id ?? -1);
      if (!resolve) continue;
      this.pending.delete(message.id ?? -1);
      resolve(message.error
        ? new Error(`MCP error: ${JSON.stringify(message.error)}`)
        : (message.result ?? {}));
    }
  }
  private fail(error: Error): void {
    this.failure = error;
    for (const resolve of this.pending.values()) resolve(error);
    this.pending.clear();
  }

  private async request(method: string, params?: unknown): Promise<any> {
    if (this.failure) throw this.failure;
    this.nextId += 1;
    const id = this.nextId;
    const response = new Promise<unknown>((resolve) => {
      this.pending.set(id, resolve);
    });
    this.proc.stdin.write(JSON.stringify({
      jsonrpc: "2.0", id, method, ...(params === undefined ? {} : { params }),
    }) + "\n");
    // A wedged server must not hang the session forever (audit 2, finding 6):
    // only this request rejects; the client stays usable afterwards. The timer
    // is cleared when the answer arrives, so a settled request does not keep
    // the event loop alive for the whole timeout.
    let timer: ReturnType<typeof setTimeout> | undefined;
    const timed = new Promise<never>((_, reject) => {
      timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`MCP request timed out after ${this.requestTimeoutMs}ms`));
      }, this.requestTimeoutMs);
    });
    try {
      const result = await Promise.race([response, timed]);
      if (result instanceof Error) throw result;
      return result as Record<string, unknown>;
    } finally {
      if (timer !== undefined) clearTimeout(timer);
    }
  }

  async initialize(): Promise<void> {
    const result = await this.request("initialize", {
      protocolVersion: MCP_PROTOCOL_VERSION,
      capabilities: {},
      clientInfo: { name: "workspacealpha", version: version() },
    });
    if (result.protocolVersion !== MCP_PROTOCOL_VERSION) {
      throw new Error("unsupported MCP protocol version");
    }
    this.initialized = true;
  }
  private async ensureInitialized(): Promise<void> {
    if (!this.initialized) await this.initialize();
  }

  async listTools(): Promise<McpTool[]> {
    await this.ensureInitialized();
    const result = await this.request("tools/list");
    return (result.tools ?? []) as McpTool[];
  }

  async callTool(name: string, args: Record<string, unknown>): Promise<string> {
    await this.ensureInitialized();
    const result = await this.request("tools/call", { name, arguments: args });
    const content = (result.content ?? []) as Array<{ text?: string }>;
    return content[0]?.text ?? "";
  }

  async close(): Promise<void> {
    this.proc.stdin.end();
    if (this.proc.exitCode !== null) return;
    this.proc.kill();
    await new Promise<void>((resolve) => {
      if (this.proc.exitCode !== null) { resolve(); return; }
      this.proc.once("exit", () => resolve());
      setTimeout(resolve, 2000).unref?.();
    });
  }
}

export interface McpServerConfig {
  name: string;
  transport: "stdio" | "http";
  command?: string;
  args?: string[];
  url?: string;
}

export function loadMcpConfig(path?: string): McpServerConfig[] {
  const configPath = path ?? join(ROOT, ".agent", "config", "mcp.json");
  if (!existsSync(configPath)) return [];
  const data = JSON.parse(readFileSync(configPath, "utf8")) as {
    servers?: McpServerConfig[];
  };
  return data.servers ?? [];
}

export function clientFor(server: McpServerConfig): McpClient {
  if (server.transport !== "stdio" || !server.command) {
    throw new Error(`unsupported MCP transport: ${server.transport}`);
  }
  return new McpClient([server.command, ...(server.args ?? [])]);
}

const STOPWORDS = new Set(["a", "an", "and", "for", "get", "in", "of", "the", "to"]);

export function routeWithMcp(
  query: string,
  tools: McpTool[],
  entries: readonly string[] = [],
): RouteDecision {
  const decision = route(query, entries);
  const tokenize = (text: string): Set<string> => new Set(
    text.toLocaleLowerCase().split(/\s+/).filter((t) => t && !STOPWORDS.has(t)));
  const queryTokens = tokenize(query);
  let best: { score: number; name: string; server: string } | undefined;
  for (const tool of tools) {
    const tokens = tokenize(tool.description ?? "");
    const overlap = [...queryTokens].filter((token) => tokens.has(token)).length;
    const score = overlap / Math.max(tokens.size, 1);
    if (overlap < 2 || score < 0.5) continue;
    if (!best || score > best.score) {
      best = { score, name: tool.name, server: tool._server ?? "local" };
    }
  }
  if (best) {
    decision.meta = {
      ...decision.meta,
      mcp_tool: { server: best.server, tool: best.name },
    };
  }
  return decision;
}
