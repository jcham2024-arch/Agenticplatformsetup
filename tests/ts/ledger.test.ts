/**
 * ledger.test.ts — seq-gapless appends, lock lifecycle, integrity guards.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import {
  existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync,
} from "node:fs";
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

test("ledger: a line without a numeric seq does not reset the chain", () => {
  // Regression: falling back to 0 made the next append reuse seq 1.
  const path = tempLedger();
  appendLedgerEvent(path, { run_id: "r1", type: "a", payload: {} });
  writeFileSync(path, readFileSync(path, "utf8") + '{"type":"no-seq"}\n', "utf8");
  appendLedgerEvent(path, { run_id: "r1", type: "b", payload: {} });
  const lines = readFileSync(path, "utf8").trim().split("\n");
  const last = JSON.parse(lines[lines.length - 1]) as { seq: number };
  assert.equal(last.seq, 2);
});

test("ledger: an unterminated final line refuses the append", () => {
  // Regression: appending onto a truncated line merged two records.
  const path = tempLedger();
  appendLedgerEvent(path, { run_id: "r1", type: "a", payload: {} });
  writeFileSync(path, readFileSync(path, "utf8") + '{"partial":', "utf8");
  assert.throws(() => appendLedgerEvent(path, { run_id: "r1", type: "b", payload: {} }),
    /unterminated/);
});

test("ledger: lockfile is released after the append", () => {
  const path = tempLedger();
  appendLedgerEvent(path, { run_id: "r1", type: "a", payload: {} });
  assert.equal(existsSync(`${path}.lock`), false);
  rmSync(path.slice(0, path.lastIndexOf("events.jsonl")), { recursive: true, force: true });
});

test("ledger: a stale lock owned by a dead process is broken, a live one is not", () => {
  const path = tempLedger();
  const lockPath = `${path}.lock`;
  // A lock whose owner PID is gone: breakable.
  writeFileSync(lockPath, "999999 deadbeef", "utf8");
  appendLedgerEvent(path, { run_id: "r1", type: "a", payload: {} });
  assert.equal(existsSync(lockPath), false);
  // A lock owned by this live process: must NOT be broken (the append waits
  // and then fails loudly rather than stealing it).
  writeFileSync(lockPath, `${process.pid} liveowner`, "utf8");
  assert.throws(() => appendLedgerEvent(path, { run_id: "r1", type: "b", payload: {} }),
    /lock busy/);
  rmSync(lockPath, { force: true });
});
