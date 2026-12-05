/**
 * loop-detector.ts — 4 signals, every turn (spec 15 Addition 2).
 *
 * TS port of .agent/tools/loop_detector.py: stateless detector over recent
 * session-log turns; returns warnings or halt. The INTEGRATOR owns the
 * response (spec 04; handling-a-loop.md). Deterministic; gate 12 = 10 fixture
 * sessions, 8 loops / 2 legitimate iterations, precision >= 0.8.
 *
 * Sidecar: loop-detector.md (invariant 8 — file >40 lines).
 */
import { readFileSync, readdirSync } from "node:fs";
import type { LoopFinding, LoopKind, LoopTurn } from "./shared/types.js";
import { pyFloat } from "./shared/float.js";

const STAGNATION_N = 3;
const FAILURE_N = 2;
const REPETITION_N = 3;
const REPETITION_WINDOW = 6;

const STRONG_PHRASES: readonly string[] = [
  "wait", "let me try differently", "this is getting complex",
  "i think i see the issue", "let me simplify",
];

function sameFootprint(a: LoopTurn, b: LoopTurn): boolean {
  return a.tree_sha === b.tree_sha && a.status === b.status;
}

/** Evaluate the recent window (oldest first). Returns signals in order. */
export function detectLoops(turns: readonly LoopTurn[]): LoopFinding[] {
  const signals: LoopFinding[] = [];
  if (turns.length < 2) return signals;

  const tail = turns.slice(-STAGNATION_N);
  if (tail.length === STAGNATION_N && tail.every((t) => sameFootprint(t, tail[0]))) {
    signals.push({
      kind: "warning", signal: "stagnation",
      detail: `identical tree sha + status for ${STAGNATION_N} turns`,
    });
  }

  const fails = turns.slice(-FAILURE_N).filter((t) => t.failure_signature);
  if (
    fails.length === FAILURE_N &&
    fails[0].failure_signature === fails[1].failure_signature
  ) {
    signals.push({
      kind: "warning", signal: "failure_persistence",
      detail: `same failure x${FAILURE_N}: ${fails[0].failure_signature}`,
    });
  }

  const window = turns.slice(-REPETITION_WINDOW);
  const seen = new Map<string, number>();
  for (const t of window) {
    if (t.tool) {
      const key = `${t.tool}\u0000${t.tool_args ?? ""}`;
      seen.set(key, (seen.get(key) ?? 0) + 1);
    }
  }
  for (const [key, count] of seen) {
    if (count >= REPETITION_N) {
      const [tool, args] = key.split("\u0000");
      signals.push({
        kind: "warning", signal: "repetition",
        detail: `${tool}(${args.slice(0, 40)}) x${count} in ${REPETITION_WINDOW} turns`,
      });
      break;
    }
  }

  let gaps = 0;
  let prevSameAction = false;
  for (let i = 1; i < turns.length; i += 1) {
    const prev = turns[i - 1];
    const cur = turns[i];
    const strong = STRONG_PHRASES.some((p) => (prev.text ?? "").toLowerCase().includes(p));
    const same = prev.tool !== null && prev.tool === cur.tool && prev.tool_args === cur.tool_args;
    if (strong && same) {
      gaps += 1;
      prevSameAction = true;
    } else {
      prevSameAction = false;
    }
  }
  if (gaps >= 1) {
    const kind: LoopKind = gaps >= 2 || prevSameAction ? "halt" : "warning";
    signals.push({
      kind, signal: "intent_gap",
      detail: `metacognitive phrase followed by same action x${gaps}`,
    });
  }
  return signals;
}

/** Halt > warning > clear. */
export function worst(signals: readonly LoopFinding[]): "halt" | "warning" | "clear" {
  if (signals.some((s) => s.kind === "halt")) return "halt";
  return signals.length ? "warning" : "clear";
}

/**
 * Gate 12: every *.json fixture in dir is {expect, name, turns}; a session is
 * "detected" when any signal fires. Emits canonical sorted-key JSON with
 * Python-faithful float rendering (precision_pct via pyFloat).
 */
export function runLoopFixtures(dir: string): { json: string; pass: boolean } {
  const files = readdirSync(dir).filter((f) => f.endsWith(".json")).sort();
  let detected = 0;
  let expectedLoop = 0;
  const misses: string[] = [];
  const misfires: string[] = [];
  for (const f of files) {
    const data = JSON.parse(readFileSync(`${dir}/${f}`, "utf-8")) as {
      expect?: unknown; name?: string; turns?: unknown;
    };
    if (!Array.isArray(data.turns)) {
      throw new Error(`fixture ${f} has no turns array`);
    }
    const found = detectLoops(data.turns as LoopTurn[]);
    const isLoop = found.length > 0;
    const expectLoop = data.expect === "loop";
    if (expectLoop) {
      expectedLoop += 1;
      if (!isLoop) misses.push(data.name ?? f);
    } else if (isLoop) {
      misfires.push(data.name ?? f);
    }
    if (isLoop) detected += 1;
  }
  // Precision = true loops / flagged; no flags on a loopless set is perfect.
  const precision = detected ? (detected - misfires.length) / detected : 1;
  const precisionPct = precision * 100;
  const json =
    `{"detected":${detected},"expected_loop":${expectedLoop},"misses":${JSON.stringify(misses)},` +
    `"misfires":${JSON.stringify(misfires)},"precision_pct":${pyFloat(precisionPct)},` +
    `"sessions":${files.length}}`;
  const ok =
    misses.length === 0 &&
    misfires.length === 0 &&
    detected / files.length >= 0.8 &&
    precision >= 0.8;
  return { json, pass: ok };
}
