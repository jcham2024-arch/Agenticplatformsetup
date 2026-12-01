/**
 * router.ts — cascade router, TS port of tools/router.py (spec 10/15).
 *
 * Byte-identical contract: same rules, keywords, weights, scoring
 * (min(sum, 0.95)), floor 0.6. runFixtures() reads the 50-query fixture and
 * emits the distribution EXACTLY as Python json.dumps does — including
 * float formatting (75.0 not 75; see pyFloat below) — so the output matches
 * tests/golden/routing/distribution.json byte-for-byte (gate 11 / G8).
 * Deterministic; the LLM never routes (invariant 3).
 *
 * Sidecar: router.md (invariant 8 — file >40 lines).
 * AUTHORED P6.3 (2026-11-28); first RUN pending node ICU fix (libicu installed).
 */

import { readFileSync } from "node:fs";
import type { RouteDecision } from "./shared/types.js";

export const CONFIDENCE_FLOOR = 0.6;

// Tier-2 classifier keywords (weighted; deterministic scoring, NOT an LLM).
const KEYWORDS: Record<string, number> = {
  spec: 0.4, constitution: 0.4, profile: 0.3, route: 0.3,
  ledger: 0.3, "diff-log": 0.3, memory: 0.2, how: 0.2,
  where: 0.2, what: 0.1, why: 0.1, relate: 0.2,
  between: 0.2, compare: 0.2,
};

const RELATIONAL = new Set(["vs", "between", "relate", "compared", "compare", "versus"]);

// PTC (NEXT-001 Phase 4): batchable task shapes route PROGRAMMATIC.
const PTC_HINTS = ["all ", "each ", "every ", "batch", "find and"];

export function executionMode(query: string): string {
  const q = query.toLowerCase();
  return PTC_HINTS.some((h) => q.includes(h)) ? "PROGRAMMATIC" : "TRADITIONAL";
}

export function ruleMatch(query: string): [string, string] | null {
  const q = query.toLowerCase();
  if (q.startsWith("/") || q.endsWith(".md") || q.includes(".json")) return ["named-anchor", "STAIR"];
  if (q.startsWith("#") || q.includes("heading:")) return ["section-heading", "STAIR"];
  if (q.startsWith("skill:") || q.startsWith("skill ")) return ["known-skill", "DIRECT"];
  const words = q.split(/\s+/);
  if (words.length >= 2 && words.some((w) => RELATIONAL.has(w))) return ["relational", "GRAPH"];
  return null;
}

export function classifierScore(query: string): number {
  const q = query.toLowerCase();
  let score = 0;
  for (const [k, w] of Object.entries(KEYWORDS)) {
    if (q.includes(k)) score += w;
  }
  return Math.min(score, 0.95);
}

export function fuzzyMatch(query: string, entries: readonly string[]): string | null {
  const qTokens = new Set(query.toLowerCase().split(/\s+/));
  let best: string | null = null;
  let bestHits = 0;
  for (const entry of entries) {
    const eTokens = new Set(
      entry.toLowerCase().replaceAll("/", " ").replaceAll("-", " ").split(/\s+/),
    );
    let hits = 0;
    for (const t of qTokens) if (eTokens.has(t)) hits += 1;
    if (hits > bestHits) {
      best = entry;
      bestHits = hits;
    }
  }
  return best;
}

export function route(
  query: string,
  entries: readonly string[] = [],
): RouteDecision {
  const hit = ruleMatch(query);
  if (hit) {
    const [ruleId, rt] = hit;
    const tokens = rt === "DIRECT" ? 0 : 400;
    return {
      query, tier: "rule", ruleId, route: rt as RouteDecision["route"],
      confidence: 1, tokens, ambiguous: false,
      meta: { execution_mode: executionMode(query) },
    };
  }
  const conf = classifierScore(query);
  if (conf >= CONFIDENCE_FLOOR) {
    return { query, tier: "classifier", ruleId: null, route: "STAIR", confidence: conf, tokens: 400, ambiguous: false, meta: {} };
  }
  const target = fuzzyMatch(query, entries);
  return {
    query, tier: "fuzzy", ruleId: null, route: "FUZZY", confidence: conf, tokens: 200,
    ambiguous: true,
    meta: { target, event: "router_ambiguous", threshold: CONFIDENCE_FLOOR },
  };
}

/** Python-faithful float rendering: json.dumps(round(x, 1)) keeps one decimal. */
export function pyFloat(n: number): string {
  const r = Math.round(n * 10) / 10;
  return Number.isInteger(r) ? r.toFixed(1) : String(r);
}

/**
 * Emit the distribution EXACTLY as Python json.dumps(sort_keys, compact) does,
 * with pyFloat for the pct fields. Key order: sorted (canonical).
 */
export function distributionJson(
  counts: { rule: number; classifier: number; fuzzy: number },
  mismatches: string[],
): string {
  const total = counts.rule + counts.classifier + counts.fuzzy;
  // Guard: empty fixture must not emit NaN (Python twin would crash; stay explicit).
  const pct = (n: number) => (total ? (n / total) * 100 : 0);
  const rulePct = pct(counts.rule);
  const rest = counts.classifier + counts.fuzzy;
  const clsPct = rest ? (counts.classifier / rest) * 100 : 0;
  const fuzzyPct = pct(counts.fuzzy);
  const mm = JSON.stringify(mismatches);
  return `{"cls_pct_of_rest":${pyFloat(clsPct)},"counts":{"classifier":${counts.classifier},"fuzzy":${counts.fuzzy},"rule":${counts.rule}},"fuzzy_pct":${pyFloat(fuzzyPct)},"mismatches":${mm},"rule_pct":${pyFloat(rulePct)},"total":${total}}`;
}

/**
 * Run the routing fixture; return the Python-identical output + pass verdict.
 * Gate 11 / G8: distribution must match tests/golden/routing/distribution.json.
 */
export function runFixtures(fixturePath: string): { json: string; pass: boolean } {
  try {
    return runFixturesInner(fixturePath);
  } catch (e) {
    // CLI contract: malformed/missing fixture exits 1 with a message, not a stack.
    return { json: `error: fixtures unreadable: ${(e as Error).message}`, pass: false };
  }
}

function runFixturesInner(fixturePath: string): { json: string; pass: boolean } {
  const data = JSON.parse(readFileSync(fixturePath, "utf-8")) as { queries?: unknown };
  if (!Array.isArray(data.queries)) {
    throw new Error("fixture has no queries array");
  }
  const counts = { rule: 0, classifier: 0, fuzzy: 0 };
  const mismatches: string[] = [];
  (data.queries as Array<{ q: string; route: string }>).forEach((q, i) => {
    const d = route(q.q);
    counts[d.tier] += 1;
    if (d.route !== q.route) {
      mismatches.push(`#${i}: ${JSON.stringify(q.q)} -> ${d.route} (expected ${q.route})`);
    }
  });
  const dist = distributionJson(counts, mismatches);
  const parsed = JSON.parse(dist) as { rule_pct: number; cls_pct_of_rest: number; fuzzy_pct: number };
  const ok = parsed.rule_pct >= 60 && parsed.cls_pct_of_rest >= 30 && parsed.fuzzy_pct < 10 && mismatches.length === 0;
  const gate = ok ? "PASS" : "FAIL";
  return { json: dist + "\nGATE 11: " + gate, pass: ok && gate === "PASS" };
}
