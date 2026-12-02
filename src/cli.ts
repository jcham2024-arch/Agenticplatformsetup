#!/usr/bin/env node
/**
 * cli.ts — single CLI dispatching eight subcommands (ADR-0005).
 * Same names, flags, and exit codes as the Python tools. Entry: node dist/cli.js
 * (bootstrap.py remains the default entry — PLAN-2 §8).
 *
 * P6.5: ALL eight subcommands LIVE — no stubs remain (router, loop-detector,
 * rebuild, hydrator, sidecars, build-wiki, bootstrap, verify).
 *
 * Sidecar: cli.md (invariant 8 — file >40 lines).
 */
import { fileURLToPath } from "node:url";
import { runBootstrap } from "./bootstrap.js";
import { hydrate } from "./hydrator.js";
import { runLoopFixtures } from "./loop-detector.js";
import { runRebuildFixtures } from "./rebuild.js";
import { runFixtures, route } from "./router.js";
import { sidecarsCheck } from "./sidecars.js";
import { runVerify } from "./verify.js";
import { buildWiki, wikiCheck } from "./wiki.js";
import { serveMcpStdio } from "./mcp-server.js";

// Repo-root-relative fixture path, resolved from this module — cwd-independent.
const ROUTING_FIXTURE = new URL("../../tests/fixtures/routing/routing-50.json", import.meta.url);
const LOOPS_FIXTURE_DIR = new URL("../../tests/fixtures/loops", import.meta.url);
const REBUILD_FIXTURE_DIR = new URL("../../tests/fixtures/rebuild", import.meta.url);

function repoRoot(): string {
  return fileURLToPath(new URL("../../", import.meta.url));
}

const SUBCOMMANDS = [
  "bootstrap", "router", "hydrator", "rebuild",
  "loop-detector", "build-wiki", "sidecars", "verify", "mcp",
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

function hydratorCmd(args: string[]): number {
  const raw = args.find((a) => !a.startsWith("--"));
  if (!raw) {
    console.error("error: hydrator requires a JSON RouteDecision argument");
    return 1;
  }
  try {
    const decision = JSON.parse(raw);
    const bundle = hydrate(decision, repoRoot());
    console.log(bundle.envelope());
    return 0;
  } catch (e) {
    console.error(`error: ${(e as Error).message}`);
    return 1;
  }
}

function buildWikiCmd(args: string[]): number {
  const root = repoRoot();
  if (args.includes("--check")) {
    const { ok, message } = wikiCheck(root);
    console.log(message);
    return ok ? 0 : 1;
  }
  const out = buildWiki(root);
  if (out.errors.length) {
    console.error(`error: ${out.errors.join("; ")}`);
    return 1;
  }
  console.log(`wiki built: ${out.pages} pages -> wiki/`);
  return 0;
}

function mcpCmd(args: string[]): number {
  if (args[0] !== "serve") {
    console.error("error: mcp requires the serve action");
    return 2;
  }
  const transportIndex = args.indexOf("--transport");
  const transport = transportIndex >= 0 ? args[transportIndex + 1] : "stdio";
  if (transport !== "stdio") {
    console.error(`error: unsupported MCP transport: ${transport ?? ""}`);
    return 2;
  }
  serveMcpStdio();
  return 0;
}

function main(argv: string[]): number | undefined {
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
    // P6.4 remainder:
    case "hydrator":
      return hydratorCmd(rest);
    case "sidecars": {
      const { ok, message } = sidecarsCheck(repoRoot());
      console.log(message);
      return ok ? 0 : 1;
    }
    case "build-wiki":
      return buildWikiCmd(rest);
    // P6.5:
    case "bootstrap": {
      const { exit, lines } = runBootstrap(repoRoot());
      for (const line of lines) console.log(line);
      return exit;
    }
    case "verify": {
      const { exit, lines } = runVerify(repoRoot(), !rest.includes("--no-fixtures"));
      for (const line of lines) console.log(line);
      return exit;
    }
    case "mcp": {
      const exit = mcpCmd(rest);
      return exit === 0 ? undefined : exit;
    }
  }
}

const exitCode = main(process.argv.slice(2));
if (exitCode !== undefined) process.exit(exitCode);
