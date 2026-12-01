/**
 * hydrator.ts — deterministic context hydrator (spec 15 Addition 1) — 0 tokens.
 *
 * TS port of .agent/tools/hydrator.py: loads role prefix + files the
 * RouteDecision names + sidecars + working memory. Assembles the envelope
 * (prompts/envelope contract) and enforces the token ceiling with truncation
 * + notice — never a silent drop (spec 10). Refuses a decision-less request
 * (invariant 3).
 *
 * Sidecar: hydrator.md (invariant 8 — file >40 lines).
 */
import { readFileSync, statSync } from "node:fs";
import { resolveInside } from "./shared/paths.js";
import type { RouteDecision } from "./shared/types.js";

const BYTES_PER_TOKEN = 4;

/** ConstraintKey registry (port of .agent/prompts/constraints.py). */
export const CONSTRAINT_KEYS = [
  "constitution", "agent_contract", "profile",
  "route_decision", "token_ceiling", "observation",
  "working_memory", "episodic", "semantic_lesson",
] as const;
export type ConstraintKey = (typeof CONSTRAINT_KEYS)[number];

/** Fail loudly if any required constraint key is unresolved (not in the registry). */
export function assertAll(keys: readonly string[]): void {
  const missing = keys.filter((k) => !CONSTRAINT_KEYS.includes(k as ConstraintKey));
  if (missing.length) {
    throw new Error(`unresolved constraint keys: ${JSON.stringify(missing)}`);
  }
}

export interface Bundle {
  route: string;
  files: Array<[string, number]>; // (path, bytes)
  parts: string[];
  truncated: boolean;
  notice: string | null;
  estTokens: number;
  envelope(): string;
}

/** Assemble the context bundle for a typed RouteDecision (invariant 3). */
export function hydrate(
  decision: RouteDecision | null,
  workspace: string,
  opts: { ceiling?: number; requiredKeys?: readonly string[] } = {},
): Bundle {
  if (decision === null || !decision.route) {
    throw new Error("hydrator requires a typed RouteDecision (invariant 3)");
  }
  const ceiling = opts.ceiling ?? 25000;
  assertAll(opts.requiredKeys ?? ["route_decision", "observation"]);

  const files: Array<[string, number]> = [];
  const parts: string[] = [];
  let total = 0;
  let truncated = false;
  let notice: string | null = null;
  const targets =
    (decision.meta?.targets as readonly string[] | undefined) ?? [];
  for (const name of targets) {
    const p = resolveInside(workspace, name);
    if (p === null) continue; // outside the workspace: never read
    let size: number;
    try {
      size = statSync(p).size;
    } catch {
      continue; // missing file: skip, like the Python twin (is_file check)
    }
    if (total + size > ceiling * BYTES_PER_TOKEN) {
      truncated = true;
      notice = `${name} (+ rest) exceeded ${ceiling} tokens`;
      break;
    }
    total += size;
    files.push([name, size]);
    try {
      parts.push(readFileSync(p, "utf-8"));
    } catch {
      files.pop(); // vanished between stat and read: skip it
      total -= size;
    }
  }
  const estTokens = Math.floor(
    files.reduce((n, f) => n + f[1], 0) / BYTES_PER_TOKEN,
  );
  const bundle: Bundle = {
    route: decision.route, files, parts, truncated, notice, estTokens,
    envelope(): string {
      const head = `[route=${decision.route} files=${files.length} est_tokens=${estTokens}]`;
      const tail = notice ? `\n[TRUNCATED: ${notice}]` : "";
      return head + "\n" + parts.join("\n") + tail;
    },
  };
  return bundle;
}
