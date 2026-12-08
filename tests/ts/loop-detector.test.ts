/**
 * loop-detector.test.ts — unit + gate-12 tests for src/loop-detector.ts
 * (port of .agent/tools/loop_detector.py; spec 15 Addition 2).
 *
 * RED first (module absent → tsc fails); GREEN with the implementation.
 * Gate 12: 10 fixture sessions, 8 loops / 2 clear, precision >= 0.8.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync, readdirSync } from "node:fs";
import path from "node:path";
import { detectLoops, runLoopFixtures, worst } from "../../src/loop-detector.js";
import type { LoopTurn } from "../../src/shared/types.js";

// Repo root from either tests/ts/ (source run) or dist/tests/ts/ (compiled run).
function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

function turn(partial: Partial<LoopTurn>): LoopTurn {
  return { tree_sha: null, status: null, failure_signature: null, tool: null, tool_args: null, text: "", ...partial };
}

test("intent gap: a turn record without text must not crash (parity with Python default)", () => {
  const turns = [
    { tree_sha: null, status: null, failure_signature: null, tool: "edit", tool_args: "same" },
    { tree_sha: null, status: null, failure_signature: null, tool: "edit", tool_args: "same" },
  ] as unknown as LoopTurn[];
  assert.doesNotThrow(() => detectLoops(turns));
});

test("stagnation: 3 identical (sha,status) turns -> warning", () => {
  const turns = [
    turn({ tree_sha: "a1", status: "run", tool: "edit", text: "one" }),
    turn({ tree_sha: "a1", status: "run", tool: "edit2", text: "two" }),
    turn({ tree_sha: "a1", status: "run", tool: "edit3", text: "three" }),
  ];
  const s = detectLoops(turns);
  assert.ok(s.some((f) => f.signal === "stagnation" && f.kind === "warning"));
});

test("stagnation: 2 identical turns are clear", () => {
  const turns = [
    turn({ tree_sha: "a1", status: "run" }),
    turn({ tree_sha: "a1", status: "run" }),
  ];
  assert.deepEqual(detectLoops(turns), []);
});

test("failure_persistence: same signature 2x at tail -> warning", () => {
  const turns = [
    turn({ failure_signature: "ERR-404" }),
    turn({ failure_signature: "ERR-404" }),
  ];
  const s = detectLoops(turns);
  assert.ok(s.some((f) => f.signal === "failure_persistence" && f.detail.includes("ERR-404")));
});

test("repetition: same tool+args 3x in 6-turn window -> warning", () => {
  const turns = [
    turn({ tool: "grep", tool_args: "needle", text: "a" }),
    turn({ tool: "grep", tool_args: "needle", text: "b" }),
    turn({ tool: "grep", tool_args: "needle", text: "c" }),
  ];
  const s = detectLoops(turns);
  assert.ok(s.some((f) => f.signal === "repetition" && f.detail.includes("grep")));
});

test("repetition: args differ -> no signal (legitimate iteration)", () => {
  // Distinct shas: all-null (sha,status) over 3 turns is stagnation (null==null).
  const turns = [
    turn({ tree_sha: "r1", tool: "grep", tool_args: "a" }),
    turn({ tree_sha: "r2", tool: "grep", tool_args: "b" }),
    turn({ tree_sha: "r3", tool: "grep", tool_args: "c" }),
  ];
  assert.deepEqual(detectLoops(turns), []);
});

test("intent_gap: strong phrase + same action pair -> halt (Python parity)", () => {
  // Python sets prev_same_action=True at the pair, so gaps==1 still yields halt
  // when the strong+same pair is the LAST pair of the window.
  const turns = [
    turn({ tool: "edit", tool_args: "f.md", text: "let me try differently" }),
    turn({ tool: "edit", tool_args: "f.md", text: "again" }),
  ];
  const s = detectLoops(turns);
  assert.ok(s.some((f) => f.signal === "intent_gap" && f.kind === "halt"));
});

test("intent_gap: pair followed by a different action -> warning", () => {
  const turns = [
    turn({ tool: "edit", tool_args: "f.md", text: "let me try differently" }),
    turn({ tool: "edit", tool_args: "f.md", text: "again" }),
    turn({ tool: "read", tool_args: "g.md", text: "moved on" }),
  ];
  const s = detectLoops(turns);
  assert.ok(s.some((f) => f.signal === "intent_gap" && f.kind === "warning"));
});

test("intent_gap: two consecutive -> halt", () => {
  const turns = [
    turn({ tool: "edit", tool_args: "f.md", text: "wait" }),
    turn({ tool: "edit", tool_args: "f.md", text: "x" }),
    turn({ tool: "edit", tool_args: "f.md", text: "wait" }),
    turn({ tool: "edit", tool_args: "f.md", text: "y" }),
  ];
  const s = detectLoops(turns);
  assert.ok(s.some((f) => f.signal === "intent_gap" && f.kind === "halt"));
});

test("intent_gap: weak fillers do not count", () => {
  const turns = [
    turn({ tool: "edit", tool_args: "f.md", text: "hmm but however" }),
    turn({ tool: "edit", tool_args: "f.md", text: "again" }),
  ];
  assert.deepEqual(detectLoops(turns), []);
});

test("intent_gap: omitted tool field on both turns never matches (Python parity)", () => {
  // An omitted tool is `undefined`, not `null`. Two tool-less turns with a
  // strong phrase must not count as "the same action".
  const turns = [
    { tree_sha: null, status: null, failure_signature: null, text: "wait" } as LoopTurn,
    { tree_sha: null, status: null, failure_signature: null, text: "again" } as LoopTurn,
  ];
  assert.deepEqual(detectLoops(turns), []);
});

test("worst: halt > warning > clear", () => {
  assert.equal(worst([]), "clear");
  assert.equal(worst([{ kind: "warning", signal: "repetition", detail: "d" }]), "warning");
  assert.equal(
    worst([{ kind: "warning", signal: "repetition", detail: "d" }, { kind: "halt", signal: "intent_gap", detail: "d" }]),
    "halt",
  );
});

test("empty turns -> no signals", () => {
  assert.deepEqual(detectLoops([]), []);
});

test("gate 12: 10 fixtures, 8 loop / 2 clear, precision >= 0.8", () => {
  const dir = path.join(repoRoot(), "tests", "fixtures", "loops");
  assert.equal(readdirSync(dir).filter((f) => f.endsWith(".json")).length, 10);
  const { json, pass } = runLoopFixtures(dir);
  const out = JSON.parse(json) as { sessions: number; detected: number; precision_pct: number };
  assert.equal(out.sessions, 10);
  assert.equal(out.detected, 8);
  assert.ok(out.precision_pct >= 80);
  assert.equal(pass, true);
  assert.ok(!json.includes("NaN"));
});
