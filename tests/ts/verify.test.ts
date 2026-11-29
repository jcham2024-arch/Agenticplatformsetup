/**
 * verify.test.ts — acceptance-script tests for src/verify.ts
 * (TS-side port of PLAN-2 §6 items; Python tools/verify.py stays canonical).
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync } from "node:fs";
import path from "node:path";
import { runVerify } from "../../src/verify.js";

// Repo root from either tests/ts/ (source run) or dist/tests/ts/ (compiled run).
function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

test("verify on the real repo: 0 failures, exit 0", () => {
  const out = runVerify(repoRoot());
  assert.match(out.lines[out.lines.length - 1], /^0 failure\(s\)$/);
  assert.equal(out.exit, 0, out.lines.join("\n"));
});

test("verify reports every gate it ran", () => {
  const out = runVerify(repoRoot());
  const text = out.lines.join("\n");
  for (const gate of [
    "200-line cap", "JSON schema_version", "no-paid-leakage",
    "seed files", "gate 10: wiki --check", "invariant 8: sidecars --check",
    "gate 11: routing fixtures", "gate 12: loop fixtures", "gate 13: rebuild fixtures",
  ]) {
    assert.ok(text.includes(gate), gate);
  }
});
