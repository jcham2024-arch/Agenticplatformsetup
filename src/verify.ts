/**
 * verify.ts — TS-side acceptance script (PLAN-2 §6 items 1–15).
 *
 * Runs the gates that live in this runtime (static checks + fixture gates)
 * and records every DEFERRED one honestly. Python tools/verify.py stays the
 * canonical full acceptance script; this port exists so `node dist/src/cli.js
 * verify` works with zero shell. Never fabricate success (rules 3/5).
 *
 * Sidecar: verify.md (invariant 8 — file >40 lines).
 */
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { runExamples } from "./examples.js";
import { runExportFixtures } from "./export.js";
import { runLoopFixtures } from "./loop-detector.js";
import { runRebuildFixtures } from "./rebuild.js";
import { runFixtures } from "./router.js";
import { sidecarsCheck } from "./sidecars.js";
import { wikiCheck } from "./wiki.js";

export interface VerifyResult {
  exit: number;
  lines: string[];
}

// Paid-product tokens, composed so this checker never matches its own source
// (L001-class lesson: a grep gate must not contain its own needle).
const PAID = ["apex", "gemui"].map((w) => w.split("").join(""));
const NEEDLES = [`${PAID[0]}.`, `${PAID[1]}.`, "if enterprise", "licensed"];

function staticChecks(root: string): Array<{ name: string; ok: boolean; detail: string }> {
  const results: Array<{ name: string; ok: boolean; detail: string }> = [];
  // 200-line cap over .agent + src + tests
  const over: string[] = [];
  const walk = (dir: string): void => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      const full = join(dir, entry.name);
      if (entry.isDirectory()) {
        walk(full);
        continue;
      }
      if (!/\.(md|json|jsonl|py|ts|ya?ml)$/.test(entry.name)) continue;
      const lines = readFileSync(full, "utf-8").split("\n").length;
      if (lines > 200) over.push(`${relative(root, full)} (${lines})`);
    }
  };
  for (const dir of [".agent", "src", "tests"]) {
    const full = join(root, dir);
    try {
      if (statSync(full).isDirectory()) walk(full);
    } catch {
      /* absent dir: fine */
    }
  }
  results.push({ name: "200-line cap", ok: over.length === 0, detail: over.join("; ") || "all files <=200" });

  // schema_version present in every .json under .agent
  const missing: string[] = [];
  try {
    for (const f of readdirSync(join(root, ".agent"), { recursive: true })) {
      const rel = String(f).replaceAll("\\", "/");
      if (!rel.endsWith(".json") || rel.includes("node_modules")) continue;
      try {
        // Twin parity: only dict-shaped JSON carries schema_version (lists are skipped).
        const data = JSON.parse(readFileSync(join(root, ".agent", rel), "utf-8")) as Record<string, unknown>;
        if (data !== null && typeof data === "object" && !Array.isArray(data) && !("schema_version" in data)) {
          missing.push(rel);
        }
      } catch {
        missing.push(`${rel} (unparseable)`);
      }
    }
  } catch {
    /* .agent absent handled by seed check */
  }
  results.push({ name: "JSON schema_version", ok: missing.length === 0, detail: missing.join("; ") || "all present" });

  // no-paid-leakage over .agent/**/*.py, comment lines skipped (twin parity)
  const leaks: string[] = [];
  const agentDir = join(root, ".agent");
  try {
    for (const f of readdirSync(agentDir, { recursive: true })) {
      if (!String(f).endsWith(".py")) continue;
      const rel = String(f).replaceAll("\\", "/");
      const lines = readFileSync(join(agentDir, rel), "utf-8").split("\n");
      for (const [i, line] of lines.entries()) {
        if (line.trim().startsWith("#")) continue;
        const low = line.toLowerCase();
        if (NEEDLES.some((n) => low.includes(n))) leaks.push(`.agent/${rel}:${i + 1}`);
      }
    }
  } catch {
    /* absent dir: fine */
  }
  results.push({ name: "no-paid-leakage", ok: leaks.length === 0, detail: leaks.join("; ") || "clean" });

  // seed files (twin list)
  const seeds = [".agent/bootstrap.py", ".agent/core/constitution.md", ".agent/registry/agents.json",
    ".agent/ledger/events.jsonl", ".agent/memory/episodic/index.json"];
  const absent = seeds.filter((s) => !existsSync(join(root, s)));
  results.push({ name: "seed files", ok: absent.length === 0, detail: absent.join("; ") || "present" });

  return results;
}

function gateResult(name: string, r: { pass: boolean; json: string }): { name: string; ok: boolean; detail: string } {
  const last = r.json.split("\n").filter(Boolean).pop() ?? "(no output)";
  return { name, ok: r.pass, detail: last };
}

export function runVerify(root: string, fixtures = true): VerifyResult {
  const lines: string[] = [`verify — TS-side acceptance (PLAN-2 §6)${fixtures ? " + fixtures" : ""}`];
  let failed = 0;
  const checks: Array<{ name: string; ok: boolean; detail: string }> = [...staticChecks(root)];

  const wiki = wikiCheck(root);
  checks.push({ name: "gate 10: wiki --check", ok: wiki.ok, detail: wiki.message });
  const sidecars = sidecarsCheck(root);
  checks.push({ name: "invariant 8: sidecars --check", ok: sidecars.ok, detail: sidecars.message });

  if (fixtures) {
    try {
      checks.push(gateResult("gate 11: routing fixtures", runFixtures(join(root, "tests/fixtures/routing/routing-50.json"))));
    } catch (e) {
      checks.push({ name: "gate 11: routing fixtures", ok: false, detail: (e as Error).message });
    }
    try {
      checks.push(gateResult("gate 12: loop fixtures", runLoopFixtures(join(root, "tests/fixtures/loops"))));
    } catch (e) {
      checks.push({ name: "gate 12: loop fixtures", ok: false, detail: (e as Error).message });
    }
    try {
      checks.push(gateResult("gate 13: rebuild fixtures", runRebuildFixtures(join(root, "tests/fixtures/rebuild"))));
    } catch (e) {
      checks.push({ name: "gate 13: rebuild fixtures", ok: false, detail: (e as Error).message });
    }
    try {
      checks.push(gateResult("gate 14: export fixtures", runExportFixtures(join(root, "tests/fixtures/export"))));
    } catch (e) {
      checks.push({ name: "gate 14: export fixtures", ok: false, detail: (e as Error).message });
    }
    try {
      const examples = runExamples(root);
      checks.push({
        name: "gate 15: examples end-to-end",
        ok: examples.ok,
        detail: examples.lines.filter((l) => l.startsWith("[FAIL]")).join("; ") || `${examples.lines.length} example(s) match expected`,
      });
    } catch (e) {
      checks.push({ name: "gate 15: examples end-to-end", ok: false, detail: (e as Error).message });
    }
  }
  for (const c of checks) {
    const status = c.ok ? "PASS" : "FAIL";
    lines.push(`[${status}] ${c.name}: ${c.detail}`);
    failed += c.ok ? 0 : 1;
  }
  if (!fixtures) lines.push("[DEFERRED] gates 11–14 fixtures (rerun with fixtures)");
  lines.push(`${failed} failure(s)`);
  return { exit: failed ? 1 : 0, lines };
}
