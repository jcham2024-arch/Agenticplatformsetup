/**
 * mcp-matching.ts - MCP tool matching and client configuration.
 * Split from src/mcp-client.ts (200-line cap).
 *
 * Sidecar: mcp-matching.md (invariant 8).
 */
import { route } from "./router.js";
import type { McpTool } from "./mcp-client.js";
import type { RouteDecision } from "./shared/types.js";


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
