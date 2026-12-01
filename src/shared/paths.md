# paths.md — sidecar for src/shared/paths.ts

## Purpose

One containment rule for the TypeScript runtime: `resolveInside(base, candidate)`
returns the real path only when it stays inside `base`, otherwise `null`.

## Contract

- `base` is the workspace root; it is resolved through `realpath` first.
- `candidate` may be relative or absolute; it resolves against `base`.
- Symlinks are resolved before the check. A link inside the workspace pointing
  outside it returns `null`.
- A target that does not exist yet is checked through its nearest existing
  parent directory, so a new file inside the workspace passes and a new file
  outside it fails.
- The boundary is `root + sep`, so `/work` does not match `/workspace`.

## Callers

- `src/hydrator.ts` — router-named target files are read only inside the workspace.
- `src/wiki.ts` — manifest `src` and `page` paths stay inside the repo/wiki root.

## Python twin

`.agent/core/permissions.py` holds `resolve_inside`; the hydrator, wiki
builder, and executor use it with the same rule.

## ADR

- ADR-0003 — no runtime dependencies; `node:path` and `node:fs` only.
