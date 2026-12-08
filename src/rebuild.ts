/**
 * rebuild.ts — reconstruct state from the ledger (specs 03/13).
 *
 * TS port of .agent/tools/rebuild.py --from-events: fold events left-to-right
 * into session state (per-run event counts, type histogram, last seq). Seq gap or bad
 * JSON = corruption stop — never skip (constitution rule 3). Gate 13: 5
 * event-stream fixtures fold byte-identically; 5 consecutive runs identical.
 *
 * Sidecar: rebuild.md (invariant 8 — file >40 lines).
 */
import { readFileSync, readdirSync } from "node:fs";
import { canonicalJson } from "./shared/canonical.js";
import type { LedgerEvent } from "./shared/types.js";

export interface RebuiltState {
  runs: Record<string, { events: number; types: Record<string, number> }>;
  last_seq: number;
}

/** Replay events into state; refuse seq gaps — corruption, never skip. */
export function foldEvents(events: readonly LedgerEvent[]): RebuiltState {
  const state: RebuiltState = { runs: {}, last_seq: 0 };
  for (const [i, event] of events.entries()) {
    if (typeof event?.schema_version !== "number") {
      throw new Error(`CORRUPTION: events[${i}]: missing schema_version`);
    }
    if (typeof event?.id !== "string") {
      throw new Error(`CORRUPTION: events[${i}]: missing id`);
    }
    if (typeof event?.ts !== "string") {
      throw new Error(`CORRUPTION: events[${i}]: missing ts`);
    }
    const seq = typeof event?.seq === "number" ? event.seq : 0;
    if (seq !== state.last_seq + 1) {
      throw new Error(
        `CORRUPTION: events[${i}]: seq gap (${state.last_seq} -> ${seq})`,
      );
    }
    state.last_seq = seq;
    const runId = event.run_id ?? "?";
    const run = (state.runs[runId] ??= { events: 0, types: {} });
    run.events += 1;
    const type = event.type ?? "?";
    run.types[type] = (run.types[type] ?? 0) + 1;
  }
  return state;
}

/**
 * Gate 13: every *.json fixture in dir is {events, expect, name}; the fold of
 * events must be byte-identical (canonical JSON) to expect. 5 fixtures, and
 * the caller re-runs 5x in the test to prove determinism.
 */
export function runRebuildFixtures(dir: string): { json: string; pass: boolean } {
  const files = readdirSync(dir).filter((f) => f.endsWith(".json")).sort();
  let fixtures = 0;
  const mismatched: string[] = [];
  for (const f of files) {
    const data = JSON.parse(readFileSync(`${dir}/${f}`, "utf-8")) as {
      events?: unknown; expect?: unknown; name?: string;
    };
    if (
      !Array.isArray(data.events) ||
      data.expect === null ||
      typeof data.expect !== "object"
    ) {
      throw new Error(`fixture ${f} needs events + expect`);
    }
    fixtures += 1;
    const actual = canonicalJson(foldEvents(data.events as LedgerEvent[]));
    const expected = canonicalJson(data.expect);
    if (actual !== expected) {
      mismatched.push(data.name ?? f);
    }
  }
  const json =
    `{"fixtures":${fixtures},"mismatched":${JSON.stringify(mismatched)}}`;
  return { json, pass: fixtures === 5 && mismatched.length === 0 };
}
