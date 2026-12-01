/**
 * sidecars.ts — sidecar convention scan (spec 11; invariant 8).
 *
 * TS port of .agent/tools/sidecars.py scan(): every src .ts file over ~40
 * lines has an adjacent same-name .md sidecar; a code change and its sidecar
 * update land in the same change set. Drift fails the build.
 *
 * Sidecar: sidecars.md (invariant 8 — file >40 lines).
 */
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

export interface SidecarScan {
  violations: string[];
  checked: string[];
}

/** Return (violations, checked) for the sidecar convention under srcDir. */
export function scan(srcDir: string, root: string = srcDir): SidecarScan {
  const violations: string[] = [];
  const checked: string[] = [];
  const walk = (dir: string): void => {
    for (const entry of readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
      if (entry.name.startsWith(".")) continue;
      const full = join(dir, entry.name);
      if (entry.isDirectory()) {
        walk(full);
        continue;
      }
      if (!entry.name.endsWith(".ts")) continue;
      const rel = relative(root, full).replaceAll("\\", "/");
      if (["node_modules", "dist", ".git"].some((p) => rel.split("/").includes(p))) continue;
      checked.push(rel);
      const text = readFileSync(full, "utf-8");
      // Count content lines, not the trailing newline.
      const lines = text.split("\n").length - (text.endsWith("\n") ? 1 : 0);
      if (lines > 40) {
        const sidecar = full.replace(/\.ts$/, ".md");
        let has = false;
        try {
          has = statSync(sidecar).isFile();
        } catch {
          has = false;
        }
        if (!has) violations.push(`${rel}: ${lines} lines but no sidecar ${entry.name.replace(/\.ts$/, ".md")}`);
      }
    }
  };
  walk(srcDir);
  return { violations, checked };
}

/** Invariant-8 check over the repo's src/ tree. */
export function sidecarsCheck(root: string): { ok: boolean; message: string } {
  const src = join(root, "src");
  const { violations, checked } = scan(src, root);
  if (violations.length) {
    return { ok: false, message: `sidecar violations: ${violations.join("; ")}` };
  }
  return { ok: true, message: `--check ok: ${checked.length} ts file(s), all sidecars present` };
}
