# cli.md — sidecar for src/cli.ts

## Purpose

Single CLI entry dispatching nine subcommands (ADR-0005): bootstrap, router,
hydrator, rebuild, loop-detector, build-wiki, sidecars, verify, mcp. Same names,
flags, and exit codes as the Python twins. `node dist/cli.js` is the alternative
entry; `bootstrap.py` remains the default (PLAN-2 §8).

## Design rationale

- Dispatch table pattern: one switch, one function per subcommand — new tools
  plug in without touching dispatch logic (open-closed).
- `router` is LIVE (P6.3): single-query routing + `--verify-fixtures` parity
  runner that prints the Python-identical distribution and exits 0/1 on the
  gate verdict.
- P6.4–P6.5: ALL eight original subcommands LIVE (router, loop-detector, rebuild,
  hydrator, sidecars, build-wiki, bootstrap, verify) — no stubs remain;
  `verify --no-fixtures` skips gates 11–14 and prints them DEFERRED.
- APS-FEATURES-001 adds `mcp serve --transport stdio`, `mcp discover --server
  <name>`, and `mcp call --server <name> --tool <name> --args <json>`;
  unsupported transports exit 2 without a fallback. The MCP server command stays
  alive until stdin closes; client commands exit after discovery or the call.

## Invariants enforced

- Same subcommand names/flags/exit codes as Python — G7–G13 parity depends on it.
- Usage text lists all nine subcommands (help contract).

## Edge cases

- No args / --help: prints usage, exit 0.
- Unknown subcommand: usage to stderr, exit 1.
- `--verify-fixtures` resolves the fixture path from the module URL (works from
  any cwd); unreadable/malformed fixture prints an `error:` line, exit 1.

## Related

- `src/router.ts` — the live implementation behind the router case.
- `src/mcp-cli.ts` — MCP serve/discover/call dispatch and ledger recording.
- ADR-0005 — module map + CLI surface decision.
