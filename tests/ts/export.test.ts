/**
 * export.test.ts — upgrade/downgrade gate 14 (WA-COMMERCIAL §5.3; spec 14).
 *
 * Downgrade (paid → open) strips extension events (`ext.*`), keeps the
 * open-core events byte-identical, and is lossless in the other direction
 * (upgrade re-adds what downgrade removed). The vendor segment inside
 * `ext.` is chosen by the emitting product; the framework names no vendor.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync } from "node:fs";
import path from "node:path";
import { downgradeFrame, upgradeFrame, runExportFixtures } from "../../src/export.js";
import type { LedgerEvent } from "../../src/shared/types.js";

// Repo root from either tests/ts/ (source run) or dist/tests/ts/ (compiled run).
function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

function ev(seq: number, type: string): LedgerEvent {
  return {
    schema_version: 1, id: `u-${seq}`, run_id: "r", turn: seq, seq,
    ts: "2026-11-27T00:00:00Z", type: type as LedgerEvent["type"], payload: {},
  };
}

test("downgrade strips ext.* events and keeps open-core events byte-identical", () => {
  const frame = [ev(1, "session_start"), ev(2, "ext.apex.merge"), ev(3, "user_input")];
  const out = downgradeFrame(frame);
  assert.deepEqual(out.map((e) => e.type), ["session_start", "user_input"]);
  // seqs renumbered so the ledger stays a gapless chain (rebuild contract)
  assert.deepEqual(out.map((e) => e.seq), [1, 2]);
});

test("downgrade strips any vendor segment under ext.", () => {
  const frame = [ev(1, "ext.gemui.render"), ev(2, "text")];
  assert.deepEqual(downgradeFrame(frame).map((e) => e.type), ["text"]);
});

test("upgrade is lossless: re-adds exactly what downgrade removed", () => {
  const frame = [ev(1, "session_start"), ev(2, "ext.apex.merge"), ev(3, "user_input")];
  const down = downgradeFrame(frame);
  const up = upgradeFrame(down, frame);
  assert.equal(up.length, frame.length);
  // types slot-for-slot identical to the original frame
  assert.deepEqual(up.map((e) => e.type), frame.map((e) => e.type));
  // open-core events keep payload identity (seq/turn renumbered by downgrade)
  for (const [i, orig] of frame.entries()) {
    if (orig.type.startsWith("ext.")) continue;
    assert.equal(JSON.stringify(up[i].payload), JSON.stringify(orig.payload), orig.type);
  }
  assert.ok(up.some((e) => e.type === "ext.apex.merge"));
});

test("schema_version is additive-only: downgrade never lowers it", () => {
  const frame = [ev(1, "session_start")];
  const out = downgradeFrame(frame, 2);
  assert.equal(out[0].schema_version, 2);
});

test("gate 14: 2 fixture frames round-trip", () => {
  const { json, pass } = runExportFixtures(path.join(repoRoot(), "tests", "fixtures", "export"));
  const out = JSON.parse(json) as { frames: number; failed: string[] };
  assert.equal(out.frames, 2);
  assert.deepEqual(out.failed, []);
  assert.equal(pass, true);
  assert.ok(!json.includes("NaN"));
});
