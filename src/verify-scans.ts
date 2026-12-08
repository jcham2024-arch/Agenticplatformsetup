/**
 * verify-scans.ts — code scans shared by the verify gates.
 *
 * Twin of the scanning rules in `.agent/tools/verify.py`: the paid-leakage
 * scan (loose needles over `.agent`, CI call-site regexes over `src/` and
 * `tests/`) and the vendor-brand scan (framework code names no vendor).
 *
 * Every needle is composed at runtime so this file never matches its own
 * source (L001: a grep gate must not contain its own needle).
 *
 * Sidecar: verify-scans.md (invariant 8 — file >40 lines).
 */
import { readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";

// Paid-product tokens, composed (L001).
const PAID = ["apex", "gemui"].map((w) => w.split("").join(""));
const BRANDS = [`${PAID[0]}.`, `${PAID[1]}.`];
const LOOSE = [...BRANDS, ["if", " enterprise"].join(""), ["lice", "nsed"].join("")];
// CI call-site regexes: code branches only, doc references allowed.
const CI_NEEDLES = [
  new RegExp(`if .*(${["lice", "nsed"].join("")}|${["enter", "prise"].join("")})`),
  new RegExp(`${PAID[0]}\\.[a-z]+\\(`),
  new RegExp(`${PAID[1]}\\.[a-z]+\\(`),
];
const SKIP_DIRS = ["node_modules", ".git", "dist", "__pycache__"];
// The checker twins hold the needle tables themselves — never scan them.
const LEAK_SELF = ["tools/verify.py", "src/verify.ts", "src/verify-scans.ts"];

function walk(root: string, suffix: string): string[] {
  try {
    return readdirSync(root, { recursive: true })
      .map((f) => String(f).replaceAll("\\", "/"))
      .filter((f) => f.endsWith(suffix));
  } catch {
    return [];
  }
}

function isSkipped(rel: string): boolean {
  return rel.split("/").some((part) => SKIP_DIRS.includes(part));
}

function isComment(line: string): boolean {
  const trimmed = line.trim();
  return trimmed.startsWith("#") || trimmed.startsWith("//");
}

/** Paid-leakage scan: loose needles over .agent, CI regexes over src/ + tests/. */
export function scanPaidLeaks(root: string): string[] {
  const leaks: string[] = [];
  const agentDir = join(root, ".agent");
  for (const rel of walk(agentDir, ".py")) {
    const lines = readFileSync(join(agentDir, rel), "utf-8").split("\n");
    for (const [i, line] of lines.entries()) {
      if (line.trim().startsWith("#")) continue;
      const low = line.toLowerCase();
      if (LOOSE.some((needle) => low.includes(needle))) {
        leaks.push(`.agent/${rel}:${i + 1}`);
      }
    }
  }
  for (const scanRoot of [join(root, "src"), join(root, "tests")]) {
    for (const rel of walk(scanRoot, ".ts").concat(walk(scanRoot, ".py"))) {
      if (isSkipped(rel) || LEAK_SELF.includes(rel)) continue;
      const lines = readFileSync(join(scanRoot, rel), "utf-8").split("\n");
      for (const [i, line] of lines.entries()) {
        if (isComment(line)) continue;
        if (CI_NEEDLES.some((needle) => needle.test(line))) {
          leaks.push(`${rel}:${i + 1}`);
        }
      }
    }
  }
  return leaks;
}

/** Vendor-brand scan: framework code names no vendor (fixtures and logs may). */
export function scanVendorBrands(root: string): string[] {
  const brands: string[] = [];
  const files: string[] = [];
  for (const rel of walk(join(root, ".agent"), ".py")) {
    files.push(join(root, ".agent", rel));
  }
  for (const rel of walk(join(root, "src"), ".ts")) {
    files.push(join(root, "src", rel));
  }
  for (const file of files) {
    const rel = relative(root, file).replaceAll("\\", "/");
    const lines = readFileSync(file, "utf-8").split("\n");
    for (const [i, line] of lines.entries()) {
      if (isComment(line)) continue;
      const low = line.toLowerCase();
      if (BRANDS.some((brand) => low.includes(brand))) brands.push(`${rel}:${i + 1}`);
    }
  }
  return brands;
}
