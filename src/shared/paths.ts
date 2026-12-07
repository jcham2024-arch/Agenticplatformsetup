/**
 * paths.ts — workspace containment helper.
 *
 * One rule for both runtimes: a path that resolves outside the workspace is
 * never read, written, or served. Symlinks are resolved component by
 * component — the same way Python's non-strict os.path.realpath does it — so
 * a link inside the workspace cannot point outside it, not even when the
 * link target does not exist yet.
 *
 * Sidecar: paths.md (invariant 8 — file >40 lines).
 */
import { lstatSync, readlinkSync, realpathSync } from "node:fs";
import { basename, dirname, isAbsolute, join, resolve, sep } from "node:path";

/** realpath when the path exists, else the resolved path unchanged. */
function realpathSafe(p: string): string {
  try {
    return realpathSync(p);
  } catch {
    return p;
  }
}

/**
 * Resolve a path that may not exist: realpath its deepest existing ancestor
 * and re-append the missing tail (Python's non-strict realpath semantics).
 */
function resolveExisting(p: string): string {
  try {
    return realpathSync(p);
  } catch {
    const tail: string[] = [];
    let cur = p;
    for (let hop = 0; hop < 64; hop += 1) {
      const parent = dirname(cur);
      if (parent === cur) return p;
      tail.unshift(basename(cur));
      cur = parent;
      try {
        return join(realpathSync(cur), ...tail);
      } catch {
        // ancestor does not exist either: keep walking up
      }
    }
    return p;
  }
}

/**
 * Resolve symlinks at `p` (the path may not exist). A dangling link is
 * resolved to its target, so the containment check sees where the write
 * would really land.
 */
function resolveLinks(p: string): string {
  let cur = p;
  for (let hop = 0; hop < 40; hop += 1) {
    let isLink = false;
    try {
      isLink = lstatSync(cur).isSymbolicLink();
    } catch {
      return resolveExisting(cur); // does not exist: resolve the existing part
    }
    if (!isLink) return resolveExisting(cur); // resolve every component
    let target: string;
    try {
      target = readlinkSync(cur);
    } catch {
      return cur;
    }
    cur = isAbsolute(target) ? resolve(target) : resolve(dirname(cur), target);
  }
  return cur;
}

/**
 * Resolve `candidate` against `base` and return the real path inside the
 * workspace, or null when it escapes. Components are resolved one at a time,
 * so a symlink is followed before the next segment is appended, and `..`
 * applies to the resolved location (Python realpath semantics).
 */
export function resolveInside(base: string, candidate: string): string | null {
  const root = realpathSafe(resolve(base));
  let cur = isAbsolute(candidate) ? sep : root;
  for (const segment of candidate.split(/[\\/]+/)) {
    if (!segment || segment === ".") continue;
    if (segment === "..") {
      cur = dirname(cur);
      continue;
    }
    cur = resolveLinks(join(cur, segment));
  }
  if (cur !== root && !cur.startsWith(root + sep)) return null;
  return cur;
}
