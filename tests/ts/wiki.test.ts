/**
 * wiki.test.ts — determinism + link-check tests for src/wiki.ts
 * (port of .agent/tools/build_wiki.py; spec 11, gate 10).
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { execFileSync } from "node:child_process";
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

test("llms.txt: twin-parity header + bullet per manifest doc", () => {
  const root = repoRoot();
  const out = buildWiki(root);
  const llms = readFileSync(path.join(root, "wiki", "llms.txt"), "utf-8");
  assert.ok(llms.startsWith("# Agenticplatformsetup wiki\n\nStatic docs index (llmstxt.org)."));
  for (const doc of out.manifest) {
    // Twin format: "- [title](page): summary-or-title"
    assert.ok(llms.includes(`- [${doc.title}](${doc.page}): ${doc.summary ?? doc.title}`), doc.title);
  }
});

test("search.json: twin-parity keys (title/page/sha/layer) and sha256[:8]", () => {
  const root = repoRoot();
  buildWiki(root);
  const search = readFileSync(path.join(root, "wiki", "search.json"), "utf-8");
  assert.ok(search.startsWith('[{"title": ')); // insertion order + default separators
  const parsed = JSON.parse(search) as Array<{ title: string; sha: string }>;
  assert.equal(parsed.length, 22);
  for (const e of parsed) assert.match(e.sha, /^[0-9a-f]{8}$/);
	});

	test("search.json: raw UTF-8 em dash; identical bytes to Python json.dumps(ensure_ascii=False)", () => {
	  const root = repoRoot();
	  const result = buildWiki(root);
	  assert.equal(result.errors.length, 0, result.errors.join("; "));
	  const search = readFileSync(path.join(root, "wiki", "search.json"), "utf-8");
	  assert.ok(search.includes("\u2014"), "manifest's em dash title must be raw UTF-8, not escaped");
	  assert.ok(!search.includes("\\u2014"), "search.json must not contain the literal escape \\u2014");
	  // execFileSync, not execSync: execSync goes through /bin/sh, which does
	  // not exist in this environment (the Termux path is stale).
	  const py = execFileSync("python3", [
	    "-c",
	    "import json,sys; sys.stdout.write(json.dumps(json.load(sys.stdin), ensure_ascii=False))",
	  ], { input: JSON.stringify(JSON.parse(search)), encoding: "utf-8" });
	  assert.equal(py, search, "Python json.dumps(ensure_ascii=False) must equal TS search.json byte-for-byte");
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
