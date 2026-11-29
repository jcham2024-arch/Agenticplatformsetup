/**
 * examples.ts — gate 15: the 3 worked examples run end-to-end (spec 15 §6).
 *
 * Each example dir holds README.md + input + expected.json. The runner
 * replays the example's documented operation and compares the result to
 * expected byte-for-byte (canonical JSON). Bootstrap validity is covered by
 * gate `bootstrap` in verify; this gate proves the examples' outputs.
 *
 * Sidecar: examples.md (invariant 8 — file >40 lines).
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { foldEvents } from "./rebuild.js";
import { route } from "./router.js";
import { detectLoops, worst } from "./loop-detector.js";
import type { LedgerEvent, LoopTurn } from "./shared/types.js";

/** Canonical sorted-key JSON for byte-stable comparisons. */
function canonical(value: unknown): string {
  return JSON.stringify(sortValue(value));
}

function sortValue(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(sortValue);
  if (value !== null && typeof value === "object") {
    const out: Record<string, unknown> = {};
    for (const k of Object.keys(value as Record<string, unknown>).sort()) {
      out[k] = sortValue((value as Record<string, unknown>)[k]);
    }
    return out;
  }
  return value;
}

function readExpected(dir: string): unknown {
  return JSON.parse(readFileSync(join(dir, "expected.json"), "utf-8"));
}

function runExample(dir: string): unknown {
  const name = dir.split("/").pop();
  if (name === "01-router-query") {
    const decision = route(".agent/core/constitution.md");
    return JSON.parse(JSON.stringify(decision));
  }
  if (name === "02-stage-loop") {
    const session = JSON.parse(readFileSync(join(dir, "session.json"), "utf-8")) as { turns: unknown };
    if (!Array.isArray(session.turns)) throw new Error("session.json has no turns");
    const signals = detectLoops(session.turns as LoopTurn[]);
    return { signals, worst: worst(signals) };
  }
  if (name === "03-rebuild") {
    const events = JSON.parse(readFileSync(join(dir, "events.json"), "utf-8")) as { events: unknown };
    if (!Array.isArray(events.events)) throw new Error("events.json has no events");
    return foldEvents(events.events as LedgerEvent[]);
  }
  throw new Error(`unknown example: ${name}`);
}

export interface ExamplesResult {
  ok: boolean;
  lines: string[];
}

/** Gate 15: every examples/ dir must replay to its expected.json. */
export function runExamples(root: string): ExamplesResult {
  const base = join(root, "examples");
  const dirs = readdirSync(base, { withFileTypes: true })
    .filter((e) => e.isDirectory() && !e.name.startsWith("."))
    .map((e) => e.name)
    .sort();
  const lines: string[] = [];
  let failed = 0;
  for (const name of dirs) {
    const dir = join(base, name);
    try {
      if (!existsSync(join(dir, "expected.json"))) throw new Error("no expected.json");
      const actual = canonical(runExample(dir));
      const expected = canonical(readExpected(dir));
      if (actual !== expected) {
        lines.push(`[FAIL] example ${name}: output differs from expected.json`);
        failed += 1;
      } else {
        lines.push(`[PASS] example ${name}: matches expected.json`);
      }
    } catch (e) {
      lines.push(`[FAIL] example ${name}: ${(e as Error).message}`);
      failed += 1;
    }
  }
  if (dirs.length < 3) {
    lines.push(`[FAIL] gate 15: expected >=3 examples, found ${dirs.length}`);
    failed += 1;
  }
  return { ok: failed === 0 && dirs.length >= 3, lines };
}
