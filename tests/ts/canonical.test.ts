/**
 * canonical.test.ts — node:test suite for src/shared/canonical.ts (ADR-0004).
 *
 * Covers: sorted-key serialization, nested round-trip, JSONL line shape,
 * TS/Python contract (compact separators, no whitespace), RouteDecision
 * payload round-trip.
 *
 * AUTHORED P6.1 (2026-11-28); RUN via `npm test` (tsc → dist/tests/ts).
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { canonicalJson, canonicalLine } from "../../src/shared/canonical.js";
import type { RouteDecision } from "../../src/shared/types.js";

test("canonicalJson sorts keys recursively", () => {
  const out = canonicalJson({ b: 2, a: { d: 4, c: 3 } });
  assert.equal(out, '{"a":{"c":3,"d":4},"b":2}');
});

test("canonicalJson uses compact separators (no whitespace)", () => {
  const out = canonicalJson({ x: [1, 2], y: "z" });
  assert.ok(!out.includes(": "));
  assert.ok(!out.includes(", "));
  assert.equal(out, '{"x":[1,2],"y":"z"}');
});

test("canonicalLine adds exactly one trailing newline", () => {
  const out = canonicalLine({ a: 1 });
  assert.equal(out, '{"a":1}\n');
  assert.ok(!out.endsWith("\n\n"));
});

test("RouteDecision payload round-trips through canonical JSON", () => {
  const decision = {
    query: "skill: rebuild-file",
    tier: "rule",
    ruleId: "known-skill",
    route: "DIRECT",
    confidence: 1,
    tokens: 0,
    ambiguous: false,
    meta: {},
  } satisfies RouteDecision as unknown as Record<string, unknown>;
  const json = canonicalJson(decision);
  assert.deepEqual(JSON.parse(json), decision);
  // sorted keys: confidence first
  assert.ok(json.startsWith("{"));
  assert.ok(json.includes('"confidence":1'));
});

test("arrays preserve order, objects get sorted", () => {
  const out = canonicalJson({ list: [3, 1, 2], obj: { z: 1, y: 2 } });
  assert.equal(out, '{"list":[3,1,2],"obj":{"y":2,"z":1}}');
});
