#!/usr/bin/env node
/**
 * cli.ts — single CLI dispatching eight subcommands (ADR-0005).
 * Same names, flags, and exit codes as the Python tools. Entry: node dist/cli.js
 * (bootstrap.py remains the default entry — PLAN-2 §8).
 *
 * P6.3: `router` is LIVE (tier routing + --verify-fixtures parity gate).
 * P6.4: `loop-detector` (gate 12) and `rebuild` (gate 13) are LIVE.
 * Remaining subcommands parse flags and exit 2 (not implemented) until their
 * parity gates land (P6.4–P6.5).
 *
 * Sidecar: cli.md (invariant 8 — file >40 lines).
 */
import { fileURLToPath } from "node:url";
import { runLoopFixtures } from "./loop-detector.js";
import { runRebuildFixtures } from "./rebuild.js";
import { runFixtures, route } from "./router.js";

// Repo-root-relative fixture path, resolved from this module — cwd-independent.
const ROUTING_FIXTURE = new URL("../../tests/fixtures/routing/routing-50.json", import.meta.url);
const LOOPS_FIXTURE_DIR = new URL("../../tests/fixtures/loops", import.meta.url);
const REBUILD_FIXTURE_DIR = new URL("../../tests/fixtures/rebuild", import.meta.url);

const SUBCOMMANDS = [
  "bootstrap", "router", "hydrator", "rebuild",
  "loop-detector", "build-wiki", "sidecars", "verify",
] as const;

type Subcommand = (typeof SUBCOMMANDS)[number];

function usage(): string {
  return [
    "usage: node dist/cli.js <subcommand> [flags]",
    "",
    "subcommands:",
    ...SUBCOMMANDS.map((s) => `  ${s}`),
    "",
    "python twins: .agent/tools/<name>.py + .agent/bootstrap.py (default entry)",
  ].join("\n");
}

function notImplemented(sub: Subcommand): number {
  console.error(`error: ${sub} is not implemented yet (lands with its parity gate, APS-P6-001 §4)`);
  return 2;
}

function routerCmd(args: string[]): number {
  if (args.includes("--verify-fixtures")) {
    const { json, pass } = runFixtures(fileURLToPath(ROUTING_FIXTURE));
    console.log(json);
    return pass ? 0 : 1;
  }
  const q = args.find((a) => !a.startsWith("--"));
  if (!q) {
    console.error("error: router requires a query or --verify-fixtures");
    return 1;
  }
  console.log(JSON.stringify(route(q), null, 2));
  return 0;
}

function loopDetectorCmd(): number {
  const { json, pass } = runLoopFixtures(fileURLToPath(LOOPS_FIXTURE_DIR));
  console.log(json + "\nGATE 12: " + (pass ? "PASS" : "FAIL"));
  return pass ? 0 : 1;
}

function rebuildCmd(): number {
  const { json, pass } = runRebuildFixtures(fileURLToPath(REBUILD_FIXTURE_DIR));
  console.log(json + "\nGATE 13: " + (pass ? "PASS" : "FAIL"));
  return pass ? 0 : 1;
}

function main(argv: string[]): number {
  const [sub, ...rest] = argv;
  if (!sub || sub === "--help" || sub === "-h") {
    console.log(usage());
    return 0;
  }
  if (!SUBCOMMANDS.includes(sub as Subcommand)) {
    console.error(`error: unknown subcommand: ${sub}`);
    console.error(usage());
    return 1;
  }
  switch (sub as Subcommand) {
    case "router":
      return routerCmd(rest);
    // P6.4:
    case "loop-detector":
      return loopDetectorCmd();
    case "rebuild":
      return rebuildCmd();
    // P6.3 remainder:
    case "hydrator":
    case "sidecars":
    case "build-wiki":
    // P6.5:
    case "bootstrap":
    case "verify":
      return notImplemented(sub as Subcommand);
  }
}

process.exit(main(process.argv.slice(2)));
