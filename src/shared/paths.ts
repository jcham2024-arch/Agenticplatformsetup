/**
 * paths.ts — workspace containment helper.
 *
 * One rule for both runtimes: a path that resolves outside the workspace is
 * never read, written, or served. Symlinks are resolved before the check, so
 * a link inside the workspace cannot point outside it.
 *
 * Sidecar: paths.md (invariant 8 — file >40 lines).
 */
import { realpathSync } from "node:fs";
import { basename, dirname, join, resolve, sep } from "node:path";

/** realpath when the path exists, else the resolved path unchanged. */
function realpathSafe(p: string): string {
  try {
    return realpathSync(p);
  } catch {
    return p;
  }
}

/**
 * Resolve `candidate` against `base` and return the real path inside the
 * workspace, or null when it escapes. A target that does not exist yet is
 * checked through its nearest existing parent.
 */
export function resolveInside(base: string, candidate: string): string | null {
  const root = realpathSafe(resolve(base));
  const abs = resolve(root, candidate);
  const real = realpathSafe(abs);
  const probe = real === abs
    ? join(realpathSafe(dirname(abs)), basename(abs))
    : real;
  if (probe !== root && !probe.startsWith(root + sep)) return null;
  return probe;
}
