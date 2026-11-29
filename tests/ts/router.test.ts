/**
 * router.test.ts — unit + parity tests for src/router.ts (node:test).
 *
 * AUTHORED P6.3 (2026-11-28); RUN via `node --test tests/ts/` — Termux/CI.
 */
import assert from "node:assert/strict";
import { test } from "node:test";
import { readFileSync } from "node:fs";
import path from "node:path";
import { route, ruleMatch, classifierScore, distributionJson, pyFloat } from "../src/router.ts";

test("rule tier: skill queries -> DIRECT at confidence 1.0", () => {
  const d = route("skill: rebuild-file");
  assert.equal(d.tier, "rule");
  assert.equal(d.route, "DIRECT");
  assert.equal(d.confidence, 1);
});

test("rule tier: .md paths -> STAIR", () => {
  const d = route(".agent/core/constitution.md");
  assert.equal(d.route, "STAIR");
  assert.equal(d.ruleId, "named-anchor");
});

test("rule tier: relational words -> GRAPH", () => {
  const d = route("registry vs role-factory responsibilities");
  assert.equal(d.route, "GRAPH");
  assert.equal(d.ruleId, "relational");
});

test("classifier tier: two domain signals reach the floor", () => {
  const d = route("how does the ledger record route decisions");
  assert.equal(d.tier, "classifier");
  assert.ok(d.confidence >= 0.6);
});

 test("fuzzy tier: no signals -> ambiguous", () => {
  const d = route("quantum flux capacitor alternatives");
  assert.equal(d.tier, "fuzzy");
  assert.equal(d.ambiguous, true);
});

test("pyFloat renders integral floats Python-style", () => {
  assert.equal(pyFloat(75), "75.0");
  assert.equal(pyFloat(68.6), "68.6");
  assert.equal(pyFloat(7.8), "7.8");
});

test("distributionJson matches golden byte-for-byte", () => {
  const golden = readFileSync(
    path.resolve(import.meta.dirname ?? ".", "..", "golden", "routing", "distribution.json"),
    "utf-8",
  ).split("\n")[0];
  const out = distributionJson({ rule: 35, classifier: 12, fuzzy: 4 }, []);
  assert.equal(out, golden);
});

test("distributionJson key order is sorted (canonical)", () => {
  const out = distributionJson({ rule: 1, classifier: 1, fuzzy: 1 }, ["#0 mismatch"]);
  const keys = Object.keys(JSON.parse(out));
  assert.deepEqual(keys, [...keys].sort());
});
