/**
 * bootstrap.test.ts — seed validation tests for src/bootstrap.ts
 * (port of .agent/bootstrap.py; spec 15 Flaw 1).
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync } from "node:fs";
import path from "node:path";
import { runBootstrap } from "../../src/bootstrap.js";

// Repo root from either tests/ts/ (source run) or dist/tests/ts/ (compiled run).
function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

test("bootstrap validates the real seed and prints the readiness line", () => {
  const out = runBootstrap(repoRoot());
  assert.equal(out.exit, 0, out.lines.join("\n"));
  assert.equal(
    out.lines[out.lines.length - 1],
    "Workspace ready. Read .agent/core/agent.md, then your profile in " +
      ".agent/profiles/ (conceptualizer, taskmaster, integrator).",
  );
});

test("bootstrap header carries the VERSION", () => {
  const out = runBootstrap(repoRoot());
  assert.match(out.lines[0], /^bootstrap: \.agent\/ seed v/);
});
