/**
 * examples.test.ts — gate 15: the 3 worked examples replay end-to-end.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync, readdirSync } from "node:fs";
import path from "node:path";
import { runExamples } from "../../src/examples.js";

// Repo root from either tests/ts/ (source run) or dist/tests/ts/ (compiled run).
function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

function exampleDirs(root: string): string[] {
  // Directories only — stray files in examples/ are not examples (CI found
  // three stale doc-tree .md files committed there; the runner ignores them).
  return readdirSync(path.join(root, "examples"), { withFileTypes: true })
    .filter((e) => e.isDirectory() && !e.name.startsWith("."))
    .map((e) => e.name)
    .sort();
}

test("gate 15: 3 examples, all matching expected.json", () => {
  const root = repoRoot();
  assert.equal(exampleDirs(root).length, 3);
  const out = runExamples(root);
  assert.equal(out.ok, true, out.lines.join("\n"));
  assert.equal(out.lines.length, 3);
  assert.ok(out.lines.every((l) => l.startsWith("[PASS]")), out.lines.join("\n"));
});

test("every example dir carries README + expected.json", () => {
  const root = repoRoot();
  for (const d of exampleDirs(root)) {
    assert.ok(existsSync(path.join(root, "examples", d, "README.md")), `${d}/README.md`);
    assert.ok(existsSync(path.join(root, "examples", d, "expected.json")), `${d}/expected.json`);
  }
});
