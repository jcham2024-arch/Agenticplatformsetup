/**
 * wiki.test.ts — determinism + link-check tests for src/wiki.ts
 * (port of .agent/tools/build_wiki.py; spec 11, gate 10).
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { buildWiki } from "../../src/wiki.js";

// Repo root from either tests/ts/ (source run) or dist/tests/ts/ (compiled run).
function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

test("gate 10: two consecutive builds byte-identical", () => {
  const root = repoRoot();
  const first = buildWiki(root);
  assert.equal(first.errors.length, 0, first.errors.join("; "));
  const before: Record<string, string> = {};
  for (const p of first.written) before[p] = readFileSync(p, "utf-8");
  const second = buildWiki(root);
  assert.equal(second.errors.length, 0);
  for (const p of second.written) {
    assert.equal(readFileSync(p, "utf-8"), before[p], `non-deterministic: ${p}`);
  }
  assert.equal(first.pages, second.pages);
  assert.ok(first.pages >= 22);
});

test("llms.txt lists every manifest doc", () => {
  const root = repoRoot();
  const out = buildWiki(root);
  const llms = readFileSync(path.join(root, "wiki", "llms.txt"), "utf-8");
  for (const doc of out.manifest) {
    // llms.txt entry format (twin parity): "# <title> (<src>)"
    assert.ok(llms.includes(`# ${doc.title} (${doc.src})`), doc.title);
  }
});

test("broken manifest src = build failure", () => {
  const out = buildWiki(repoRoot(), {
    manifest: [{ layer: "T", id: "ghost", title: "ghost", src: "no/such/file.md", page: "ghost.html" }],
    outDir: path.join(repoRoot(), "wiki"),
  });
  assert.equal(out.errors.length, 1);
  assert.match(out.errors[0], /manifest src missing: no\/such\/file\.md/);
  assert.equal(out.pages, 0);
});
