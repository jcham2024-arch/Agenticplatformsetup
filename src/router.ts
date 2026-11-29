/**
 * router.ts — cascade router, TS port of tools/router.py (spec 10/15).
 *
 * Byte-identical contract: same rules, keywords, weights, scoring
 * (min(sum, 0.95)), floor 0.6. verifyFixtures() reads the 50-query fixture and
 * emits the distribution EXACTLY as Python json.dumps does — including
 * float formatting (75.0 not 75; see pyFloat below) — so the output matches
 * tests/golden/routing/distribution.json byte-for-byte (gate 11 / G8).
 *
 * Ruling (P6.3): Python json.dumps renders integral floats as "75.0" while
 * JSON.stringify renders "75". The distribution emitter owns float formatting
 * via pyFloat(); canonical.ts stays float-naive for objects without this issue.
 * Deterministic; the LLM never routes (invariant 3).
 *
 * Sidecar: router.md (invariant 8 — file >40 lines).
 * AUTHORED P6.3 (2026-11-28); RUN when node works on device (ICU fix pending).
 */
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const CONFIDENCE_FLOOR = 0.6;

export interface RouteDecision {
  query: string;
  tier: "rule" | "classifier" | "fuzzy";
  ruleId: string | null;
  route: "DIRECT" | "STAIR" | "GRAPH" | "FUZZY";
  confidence: number;
  tokens: number;
  ambiguous: boolean;
  meta: Record<string, unknown>;
}

const RULES: Array<[string, string]> = [
  ["known-skill", "skill"],
  ["named-anchor", "STAIR"],
  ["section-heading", "STAIR"],
  ["relational", "GRAPH"],
];

const KEYWORDS: Record<string, number> = {
  spec: 0.4, constitution: 0.4, profile: 0.3, route: 0.3,
  ledger: 0.3, "diff-log": 0.3, memory: 0.2, how: 0.2,
  where: 0.2, what: 0.1, why: 0.1, relate: 0.2,
  between: 0.2, compare: 0.2,
};

const RELATIONAL = new Set(["vs", "between", "relate", "compared", "compare", "versus"]);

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
    const eTokens = new Set(entry.toLowerCase().replaceAll("/", " ").replaceAll("-", " ").split(/\s+/));
    let hits = 0;
    for (const t of qTokens) if (eTokens.has(t)) hits += 1;
    if (hits > bestHits) {
      best = entry;
      bestHits = hits;
    }
  }
  return best;
}

export function route(query: string, entries: readonly string[] = []): RouteDecision {
  const hit = ruleMatch(query);
  if (hit) {
    const [ruleId, rt] = hit;
    const tokens = rt === "DIRECT" ? 0 : 400;
    return { query, tier: "rule", ruleId, route: rt as RouteDecision["route"], confidence: 1, tokens, ambiguous: false, meta: {} };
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

/** Python-faithful float rendering: json.dumps(round(x,1)) keeps one decimal. */
export function pyFloat(n: number): string {
  const r = Math.round(n * 10) / 10;
  return Number.isInteger(r) ? r.toFixed(1) : String(r);
}

/**
 * Emit the distribution EXACTLY as Python json.dumps(sort_keys, compact) does,
 * with pyFloat for the pct fields. Key order: sorted (canonical).
 */
export function distributionJson(counts: { rule: number; classifier: number; fuzzy: number }, mismatches: string[]): string {
  const total = counts.rule + counts.classifier + counts.fuzzy;
  const rulePct = (counts.rule / total) * 100;
  const rest = counts.classifier + counts.fuzzy;
  const clsPct = rest ? (counts.classifier / rest) * 100 : 0;
  const fuzzyPct = (counts.fuzzy / total) * 100;
  const mm = JSON.stringify(mismatches);
  return `{"cls_pct_of_rest":${pyFloat(clsPct)},"counts":{"classifier":${counts.classifier},"fuzzy":${counts.fuzzy},"rule":${counts.rule}},"fuzzy_pct":${pyFloat(fuzzyPct)},"mismatches":${mm},"rule_pct":${pyFloat(rulePct)},"total":${total}}`;
}

export function runFixtures(fixturePath?: string): { json: string; pass: boolean } {
  const here = path.dirname(fileURLToPath(import.meta.url));
  const fp = fixturePath ?? path.resolve(here, "..", "..", "tests", "fixtures", "routing", "routing-50.json");
  const data = JSON.parse(readFileSync(fp, "utf-8"));
  const counts = { rule: 0, classifier: 0, fuzzy: 0 };
  const mismatches: string[] = [];
  (data.queries as Array<{ q: string; route: string }>).forEach((q, i) => {
    const d = route(q.q);
    counts[d.tier] += 1;
    if (d.route !== q.route) mismatches.push(`#${i}: ${JSON.stringify(q.q)} -> ${d.route} (expected ${q.route})`);
  });
  const json = distributionJson(counts, mismatches) + "\nGATE 11: " + (mismatches.length === 0 && counts.rule / (counts.rule + counts.classifier + counts.fuzzy) >= 0.6 ? "PASS" : "FAIL");
  const parsed = JSON.parse(distributionJson(counts, mismatches));
  const ok = parsed.rule_pct >= 60 && parsed.cls_pct_of_rest >= 30 && parsed.fuzzy_pct < 10 && mismatches.length === 0;
  return { json, pass: ok };
}
