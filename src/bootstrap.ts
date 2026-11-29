/**
 * bootstrap.ts — drop-in entry for the .agent/ seed (spec 15, Flaw 1 fix).
 *
 * TS port of .agent/bootstrap.py: validates the seed (CONTEXT.md ↔ tree),
 * builds the wiki, prints readiness. Exit 0 = workspace ready; exit 1 =
 * validation failure with the report (no silent fallback — rule 3).
 *
 * Sidecar: bootstrap.md (invariant 8 — file >40 lines).
 */
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join, relative } from "node:path";
import { buildWiki } from "./wiki.js";

const REQUIRED = [
  ".agent/core/agent.md",
  ".agent/core/constitution.md",
  ".agent/core/protocol.md",
  ".agent/registry/agents.json",
  ".agent/logs/diff-log.jsonl",
  ".agent/ledger/events.jsonl",
  ".agent/memory/episodic/index.json",
];

/** Extract .agent/... paths referenced in CONTEXT.md (index authority). */
function indexedPaths(contextText: string): Set<string> {
  const found = contextText.match(/\.agent\/[A-Za-z0-9_\-./]+/g) ?? [];
  return new Set([...found].map((p) => p.replace(/\.+$/, "")));
}

export function validateSeed(root: string): { errors: string[]; notes: string[] } {
  const errors: string[] = [];
  const notes: string[] = [];
  for (const rel of REQUIRED) {
    if (!existsSync(join(root, rel))) errors.push(`missing required seed file: ${rel}`);
  }
  const contextPath = join(root, "CONTEXT.md");
  if (existsSync(contextPath)) {
    const referenced = indexedPaths(readFileSync(contextPath, "utf-8"));
    const referencedOnDisk = new Set(
      [...referenced].filter((p) => {
        const sub = p.slice(".agent/".length);
        return sub.includes("/") && existsSync(join(root, p));
      }),
    );
    const onDisk = new Set<string>();
    const walk = (dir: string): void => {
      for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const full = join(dir, entry.name);
        if (entry.isDirectory()) {
          walk(full);
          continue;
        }
        if (entry.name.startsWith(".")) continue;
        const rel = relative(root, full).replaceAll("\\", "/");
        if (rel.includes("logs/sessions") || rel.includes("logs/builds")) continue;
        onDisk.add(rel);
      }
    };
    walk(join(root, ".agent"));
    const unindexed = [...onDisk].filter((p) => !referencedOnDisk.has(p)).sort();
    if (unindexed.length) {
      notes.push(
        `${unindexed.length} file(s) on disk not fully referenced in CONTEXT.md ` +
          "(rule 10 check — §B lists per-area, not full paths; informational)",
      );
    }
  } else {
    errors.push("CONTEXT.md missing at workspace root");
  }
  return { errors, notes };
}

export function runBootstrap(root: string): { exit: number; lines: string[] } {
  const lines: string[] = [];
  const versionFile = join(root, ".agent", "VERSION");
  const version = existsSync(versionFile)
    ? readFileSync(versionFile, "utf-8").trim()
    : "unknown";
  lines.push(`bootstrap: .agent/ seed v${version}`);
  const { errors, notes } = validateSeed(root);
  for (const e of errors) lines.push(`ERROR: ${e}`);
  for (const n of notes) lines.push(`NOTE:  ${n}`);
  if (errors.length) {
    lines.push("bootstrap FAILED — fix the seed; nothing was built.");
    return { exit: 1, lines };
  }
  const wiki = join(root, ".agent", "tools", "build_wiki.py");
  if (existsSync(wiki)) {
    const result = buildWiki(root);
    if (result.errors.length) {
      lines.push(`ERROR: wiki build failed: ${result.errors.join("; ")}`);
      return { exit: 1, lines };
    }
    lines.push(`wiki built: ${result.pages} pages -> ${join(root, "wiki")}`);
  } else {
    lines.push("NOTE:  tools/build_wiki.py not present; skipping wiki build");
  }
  lines.push(
    "Workspace ready. Read .agent/core/agent.md, then your profile in " +
      ".agent/profiles/ (conceptualizer, taskmaster, integrator).",
  );
  return { exit: 0, lines };
}
