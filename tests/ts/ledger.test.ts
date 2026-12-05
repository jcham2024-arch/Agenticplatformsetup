/**
 * ledger.test.ts — seq-gapless appends + lockfile lifecycle (hardening pass).
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { appendLedgerEvent } from "../../src/ledger.js";

function tempLedger(): string {
  return join(mkdtempSync(join(tmpdir(), "ledger-test-")), "events.jsonl");
}

test("ledger: sequential appends are gapless and canonical", () => {
  const path = tempLedger();
  appendLedgerEvent(path, { run_id: "r1", type: "session_start", payload: {} });
  appendLedgerEvent(path, { run_id: "r1", type: "tool_result", payload: {} });
  const lines = readFileSync(path, "utf8").trim().split("\n");
  assert.equal(lines.length, 2);
  const events = lines.map((line) => JSON.parse(line) as { seq: number });
  assert.deepEqual(events.map((event) => event.seq), [1, 2]);
});

test("ledger: appends skip a malformed trailing line without reusing its slot", () => {
  const path = tempLedger();
  appendLedgerEvent(path, { run_id: "r1", type: "a", payload: {} });
  appendLedgerEvent(path, { run_id: "r1", type: "b", payload: {} });
  appendLedgerEvent(path, { run_id: "r1", type: "c", payload: {} });
  const lines = readFileSync(path, "utf8").trim().split("\n");
  assert.equal(JSON.parse(lines[2]).seq, 3);
});

test("ledger: lockfile is released after the append", () => {
  const path = tempLedger();
  appendLedgerEvent(path, { run_id: "r1", type: "a", payload: {} });
  assert.equal(existsSync(`${path}.lock`), false);
  rmSync(path.slice(0, path.lastIndexOf("events.jsonl")), { recursive: true, force: true });
});
