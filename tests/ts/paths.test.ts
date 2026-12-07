/**
 * paths.test.ts — workspace containment rules.
 *
 * A path that resolves outside the workspace is never read, written, or
 * served. Covers the helper plus the hydrator and wiki call sites.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync, mkdirSync, mkdtempSync, realpathSync, symlinkSync, writeFileSync } from "node:fs";

import { tmpdir } from "node:os";
import path from "node:path";
import { resolveInside } from "../../src/shared/paths.js";
import { hydrate } from "../../src/hydrator.js";
import { buildWiki } from "../../src/wiki.js";
import type { RouteDecision } from "../../src/shared/types.js";

function tmpWorkspace(): string {
  return mkdtempSync(path.join(tmpdir(), "agent-paths-"));
}

function decision(targets: string[]): RouteDecision {
  return {
    query: "test", tier: "rule", ruleId: "named-anchor", route: "STAIR",
    confidence: 1, tokens: 400, ambiguous: false, meta: { targets },
  };
}

test("a path inside the workspace resolves", () => {
  const ws = tmpWorkspace();
  writeFileSync(path.join(ws, "a.md"), "hi");
  assert.equal(resolveInside(ws, "a.md"), path.join(realpathSync(ws), "a.md"));
});

test("a parent-relative path that escapes is rejected", () => {
  const ws = tmpWorkspace();
  assert.equal(resolveInside(ws, "../outside.md"), null);
  assert.equal(resolveInside(ws, "../../etc/passwd"), null);
});

test("an absolute path outside the workspace is rejected", () => {
  const ws = tmpWorkspace();
  assert.equal(resolveInside(ws, "/etc/passwd"), null);
});

test("a sibling directory sharing the workspace prefix is rejected", () => {
  const base = tmpWorkspace();
  const ws = path.join(base, "work");
  const sibling = path.join(base, "work-other");
  mkdirSync(ws);
  mkdirSync(sibling);
  writeFileSync(path.join(sibling, "secret.txt"), "s");
  assert.equal(resolveInside(ws, path.join(sibling, "secret.txt")), null);
});

test("a symlink pointing outside the workspace is rejected", () => {
  const ws = tmpWorkspace();
  const outside = path.join(tmpWorkspace(), "secret.txt");
  writeFileSync(outside, "s");
  try {
    // Symlink creation may be unavailable on the target filesystem.
    symlinkSync(outside, path.join(ws, "link.txt"));
  } catch {
    return; // filesystem does not support symlinks here
  }
  assert.equal(resolveInside(ws, "link.txt"), null);
});

test("a symlink to a directory plus a nonexistent child is rejected", () => {
  // Regression: realpathSync throws on the missing component, so the
  // one-level parent fallback left the path looking inside the workspace.
  const ws = tmpWorkspace();
  const outside = tmpWorkspace();
  try {
    symlinkSync(outside, path.join(ws, "dir"));
  } catch {
    return; // filesystem does not support symlinks here
  }
  assert.equal(resolveInside(ws, path.join("dir", "missing_dir", "file.txt")), null);
});

test("a dangling symlink pointing outside is rejected", () => {
  // Regression: the check saw the link path (inside) while the write would
  // land on the link target (outside).
  const ws = tmpWorkspace();
  const outside = tmpWorkspace();
  try {
    symlinkSync(path.join(outside, "not-there.txt"), path.join(ws, "dangling"));
  } catch {
    return;
  }
  assert.equal(resolveInside(ws, "dangling"), null);
});

test("a symlink pointing inside the workspace is allowed", () => {
  const ws = tmpWorkspace();
  writeFileSync(path.join(ws, "inside.md"), "ok");
  try {
    symlinkSync(path.join(ws, "inside.md"), path.join(ws, "link.md"));
  } catch {
    return;
  }
  assert.equal(resolveInside(ws, "link.md"), path.join(realpathSync(ws), "inside.md"));
});

test("a parent step through a symlinked directory cannot escape", () => {
  const ws = tmpWorkspace();
  const outside = tmpWorkspace();
  try {
    symlinkSync(outside, path.join(ws, "dir"));
  } catch {
    return;
  }
  // Raw string, not path.join: path.join would collapse ".." lexically
  // before the resolver ever sees it.
  assert.equal(resolveInside(ws, "dir/../escape.md"), null);
});

test("hydrator skips a target that escapes the workspace", () => {
  const ws = tmpWorkspace();
  writeFileSync(path.join(ws, "inside.md"), "ok");
  const outside = path.join(tmpWorkspace(), "secret.txt");
  writeFileSync(outside, "secret");
  const b = hydrate(decision(["inside.md", outside, "../escape.md"]), ws);
  assert.deepEqual(b.files.map((f) => f[0]), ["inside.md"]);
  assert.ok(!b.envelope().includes("secret"));
});

test("wiki build refuses a manifest page outside the wiki root", () => {
  const root = tmpWorkspace();
  const prompts = path.join(root, ".agent", "prompts");
  mkdirSync(prompts, { recursive: true });
  writeFileSync(path.join(root, "doc.md"), "# doc");
  writeFileSync(
    path.join(prompts, "docs-manifest.json"),
    JSON.stringify([
      { layer: "l", id: "d", title: "t", src: "doc.md", page: "../escape.html" },
    ]),
  );
  const out = buildWiki(root, {
    outDir: path.join(root, "wiki"),
    manifest: [
      { layer: "l", id: "d", title: "t", src: "doc.md", page: "../escape.html" },
    ],
  });
  assert.ok(out.errors.length > 0);
  assert.ok(!existsSync(path.join(root, "escape.html")));
});
