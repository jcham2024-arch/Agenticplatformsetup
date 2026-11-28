#!/usr/bin/env node
/**
 * cli.ts — single CLI dispatching eight subcommands (ADR-0005).
 * Same names, flags, and exit codes as the Python tools. Entry: node dist/cli.js
 * (bootstrap.py remains the default entry — PLAN-2 §8).
 *
 * P6.2: subcommands parse flags and exit 2 (not implemented) except where noted.
 * P6.3–P6.5 replace stubs module by module behind the parity gates G7–G13.
 */
import { RouteDecision } from "./types/route.js";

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
    // P6.3 (read-only tools) — implemented behind parity gates:
    case "router":
      return notImplemented("router");
    case "hydrator":
      return notImplemented("hydrator");
    case "sidecars":
      return notImplemented("sidecars");
    case "build-wiki":
      return notImplemented("build-wiki");
    // P6.4 (stateful):
    case "rebuild":
      return notImplemented("rebuild");
    case "loop-detector":
      return notImplemented("loop-detector");
    // P6.5:
    case "bootstrap":
      return notImplemented("bootstrap");
    case "verify":
      return notImplemented("verify");
  }
}

process.exit(main(process.argv.slice(2)));
