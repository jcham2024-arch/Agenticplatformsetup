/**
 * rebuild.test.ts — unit + gate-13 tests for src/rebuild.ts
 * (port of .agent/tools/rebuild.py --from-events; specs 03/13).
 *
 * Gate 13: 5 event-stream fixtures fold byte-identically to their expected
 * state snapshot; 5 consecutive runs are identical.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync, readdirSync } from "node:fs";
import path from "node:path";
import { foldEvents, runRebuildFixtures } from "../../src/rebuild.js";
import type { LedgerEvent, LedgerEventType } from "../../src/shared/types.js";

// Repo root from either tests/ts/ (source run) or dist/tests/ts/ (compiled run).
function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

function ev(seq: number, runId = "run-1", type: LedgerEventType = "user_input"): LedgerEvent {
  return {
    schema_version: 1, id: `u-${seq}`, run_id: runId, turn: seq,
    seq, ts: `2026-11-27T00:00:0${(seq % 10)}Z`, type, payload: {},
  };
}

test("fold: empty events -> empty state", () => {
  const state = foldEvents([]);
  assert.deepEqual(state, { last_seq: 0, runs: {} });
});

test("fold: counts events per run and per type", () => {
  const state = foldEvents([ev(1, "a", "session_start"), ev(2, "a"), ev(3, "b")]);
  assert.equal(state.last_seq, 3);
  assert.equal(state.runs.a.events, 2);
  assert.equal(state.runs.b.events, 1);
  assert.equal(state.runs.a.types.user_input, 1);
  assert.equal(state.runs.a.types.session_start, 1);
});

test("fold: seq gap -> corruption error (never skip)", () => {
  assert.throws(() => foldEvents([ev(1), ev(3)]), /seq gap/);
});

test("fold: deterministic — same events, same state, always", () => {
  const events = [ev(1), ev(2, "run-1", "spec_gap"), ev(3)];
  assert.equal(JSON.stringify(foldEvents(events)), JSON.stringify(foldEvents([...events])));
});

test("gate 13: 5 fixtures byte-identical, 5 consecutive runs", () => {
  const dir = path.join(repoRoot(), "tests", "fixtures", "rebuild");
  assert.equal(readdirSync(dir).filter((f) => f.endsWith(".json")).length, 5);
  const first = runRebuildFixtures(dir);
  assert.equal(first.pass, true, first.json);
  for (let i = 0; i < 4; i += 1) {
    assert.equal(runRebuildFixtures(dir).json, first.json, `run ${i + 2} diverged`);
  }
  const out = JSON.parse(first.json) as { fixtures: number; mismatched: string[] };
  assert.equal(out.fixtures, 5);
  assert.deepEqual(out.mismatched, []);
  assert.ok(!first.json.includes("NaN"));
});
