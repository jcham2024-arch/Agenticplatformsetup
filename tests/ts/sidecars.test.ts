/**
 * sidecars.test.ts — sidecar convention tests for src/sidecars.ts
 * (port of .agent/tools/sidecars.py; invariant 8).
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { scan } from "../../src/sidecars.js";

test("ts file over 40 lines without sidecar is a violation", () => {
  const dir = path.join(tmpdir(), `sidecars-fixture-${Date.now()}`);
  mkdirSync(path.join(dir, "src"), { recursive: true });
  const body = Array.from({ length: 41 }, (_, i) => `line ${i}`).join("\n") + "\n";
  writeFileSync(path.join(dir, "src", "big.ts"), body);
  writeFileSync(path.join(dir, "src", "small.ts"), "export {};\n");
  try {
    const { violations, checked } = scan(dir, dir);
    assert.deepEqual(checked.sort(), ["src/small.ts", "src/big.ts"].sort());
    const hit = violations.find((v) => v.includes("big.ts"));
    assert.match(hit ?? "", /41 lines but no sidecar big\.md/);
    assert.ok(!violations.some((v) => v.includes("small.ts")));
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("a file of exactly 40 lines needs no sidecar", () => {
  const dir = path.join(tmpdir(), `sidecars-edge-${Date.now()}`);
  mkdirSync(path.join(dir, "src"), { recursive: true });
  const body = Array.from({ length: 40 }, (_, i) => `line ${i}`).join("\n") + "\n";
  writeFileSync(path.join(dir, "src", "edge.ts"), body);
  try {
    const { violations } = scan(dir, dir);
    assert.deepEqual(violations, []);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("ts file with an adjacent .md sidecar passes", () => {
  const dir = path.join(tmpdir(), `sidecars-ok-${Date.now()}`);
  mkdirSync(path.join(dir, "src"), { recursive: true });
  const body = Array.from({ length: 41 }, (_, i) => `line ${i}`).join("\n") + "\n";
  writeFileSync(path.join(dir, "src", "mod.ts"), body);
  writeFileSync(path.join(dir, "src", "mod.md"), "# sidecar\n");
  try {
    const { violations } = scan(dir, dir);
    assert.deepEqual(violations, []);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
