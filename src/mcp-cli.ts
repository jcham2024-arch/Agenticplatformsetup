/**
 * mcp-cli.ts — MCP CLI dispatch for serve, discover, and call.
 * Sidecar: mcp-cli.md.
 */
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { clientFor, loadMcpConfig } from "./mcp-matching.js";
import { appendLedgerEvent } from "./ledger.js";
import { serveMcpStdio } from "./mcp-server.js";

const ROOT = fileURLToPath(new URL("../../", import.meta.url));

function option(args: string[], name: string): string | undefined {
  const index = args.indexOf(name);
  return index >= 0 ? args[index + 1] : undefined;
}

function recordCall(server: string, tool: string, result: string): void {
  const path = join(ROOT, ".agent", "ledger", "events.jsonl");
  appendLedgerEvent(path, {
    schema_version: 1, run_id: "mcp-cli", type: "mcp_call",
    payload: { server, tool, result },
  });
}

export async function runMcpCmd(args: string[]): Promise<number | undefined> {
  const action = args[0];
  if (action === "serve") {
    const transport = option(args, "--transport") ?? "stdio";
    if (transport !== "stdio") {
      console.error(`error: unsupported MCP transport: ${transport}`);
      return 2;
    }
    // serveMcpStdio's stdin close listener owns process.exit; returning
    // undefined lets cli.ts skip process.exit so stdin can still be read.
    serveMcpStdio();
    return undefined;
  }
  const serverName = option(args, "--server");
  if (!serverName) {
    console.error("error: mcp discover/call requires --server");
    return 2;
  }
  const server = loadMcpConfig(option(args, "--config"))
    .find((entry) => entry.name === serverName);
  if (!server) {
    console.error(`error: unknown MCP server: ${serverName}`);
    return 1;
  }
  const client = clientFor(server);
  try {
    if (action === "discover") {
      for (const tool of await client.listTools()) {
        console.log(tool.name);
      }
      return 0;
    }
    if (action === "call") {
      const tool = option(args, "--tool");
      if (!tool) {
        console.error("error: mcp call requires --tool");
        return 2;
      }
      const callArgs = JSON.parse(option(args, "--args") ?? "{}");
      const result = await client.callTool(tool, callArgs);
      recordCall(serverName, tool, result);
      console.log(result);
      return 0;
    }
  } catch (error) {
    console.error(`error: ${error instanceof Error ? error.message : String(error)}`);
    return 1;
  } finally {
    await client.close();
  }
  console.error("error: unknown MCP action");
  return 2;
}
