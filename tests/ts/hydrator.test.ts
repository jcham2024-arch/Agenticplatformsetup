/**
 * hydrator.test.ts — unit tests for src/hydrator.ts
 * (port of .agent/tools/hydrator.py; spec 15 Addition 1, invariant 3).
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { existsSync } from "node:fs";
import path from "node:path";
import { hydrate } from "../../src/hydrator.js";
import type { RouteDecision } from "../../src/shared/types.js";

// Repo root from either tests/ts/ (source run) or dist/tests/ts/ (compiled run).
function repoRoot(): string {
  let dir = path.resolve(import.meta.dirname ?? ".");
  while (!existsSync(path.join(dir, "package.json"))) dir = path.dirname(dir);
  return dir;
}

function fixtureDir(): string {
  return path.join(repoRoot(), "tests", "fixtures", "hydrator");
}

function decision(targets: string[], route: RouteDecision["route"] = "STAIR"): RouteDecision {
  return {
    query: "test", tier: "rule", ruleId: "named-anchor", route,
    confidence: 1, tokens: 400, ambiguous: false, meta: { targets },
  };
}

test("refuses a decision-less request (invariant 3)", () => {
  assert.throws(
    () => hydrate(null as unknown as RouteDecision, fixtureDir()),
    /invariant 3/,
  );
});

test("unknown constraint key fails loudly", () => {
  assert.throws(
    () => hydrate(decision(["a.md"]), fixtureDir(), { requiredKeys: ["route_decision", "bogus_key"] }),
    /unresolved constraint keys/,
  );
});

test("assembles named files in order, skips missing", () => {
  const b = hydrate(decision(["a.md", "gone.md", "b.md"]), fixtureDir());
  assert.deepEqual(b.files.map((f) => f[0]), ["a.md", "b.md"]);
  assert.equal(b.parts.length, 2);
  assert.equal(b.truncated, false);
  // Python: sum(bytes) // BYTES_PER_TOKEN — floored over the TOTAL, not per file.
  assert.equal(b.estTokens, Math.floor(b.files.reduce((n, f) => n + f[1], 0) / 4));
});

test("envelope head matches the prompts/envelope contract", () => {
  const b = hydrate(decision(["a.md"]), fixtureDir());
  const [path0, bytes0] = b.files[0];
  assert.ok(path0.endsWith("a.md"));
  assert.ok(b.envelope().startsWith(`[route=STAIR files=1 est_tokens=${Math.floor(bytes0 / 4)}]`));
});

test("over-ceiling bundle truncates at file boundaries with a notice", () => {
  const b = hydrate(decision(["big.md", "a.md"]), fixtureDir(), { ceiling: 1 });
  assert.equal(b.truncated, true);
  assert.match(b.notice ?? "", /big\.md \(\+ rest\) exceeded 1 tokens/);
  assert.deepEqual(b.files, []);
});

test("deterministic: same inputs, same bundle text, always", () => {
  const one = hydrate(decision(["a.md", "b.md"]), fixtureDir()).envelope();
  const two = hydrate(decision(["a.md", "b.md"]), fixtureDir()).envelope();
  assert.equal(one, two);
});
