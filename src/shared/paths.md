# paths.md — sidecar for src/shared/paths.ts

## Purpose

One containment rule for the TypeScript runtime: `resolveInside(base, candidate)`
returns the real path only when it stays inside `base`, otherwise `null`.

## Contract

- `base` is the workspace root; it is resolved through `realpath` first.
- `candidate` may be relative or absolute; it resolves against `base`.
- Symlinks are resolved component by component — the same way Python's
  non-strict `os.path.realpath` does it. A link inside the workspace pointing
  outside it returns `null`.
- A dangling link (target does not exist yet) is resolved to its target, so a
  write through it is judged by where it really lands.
- A target that does not exist yet is checked through its deepest existing
  ancestor, so a new file inside the workspace passes and a new file outside
  it fails.
- `..` applies to the *resolved* location: a symlinked directory cannot be
  used to step outside the workspace.
- The boundary is `root + sep`, so `/work` does not match `/workspace`.

## Callers

- `src/hydrator.ts` — router-named target files are read only inside the workspace.
- `src/wiki.ts` — manifest `src` and `page` paths stay inside the repo/wiki root.

## Python twin

`.agent/core/permissions.py` holds `resolve_inside`; the hydrator, wiki
builder, and executor use it with the same rule.

## ADR

- ADR-0003 — no runtime dependencies; `node:path` and `node:fs` only.
