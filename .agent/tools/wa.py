"""wa — WorkspaceAlpha CLI dispatcher (stdlib only).

Subcommands: `wa mcp serve|discover|call`. Replay lives in tools/replay.py
as a standalone script (it is not a `wa` subcommand).
"""
from __future__ import annotations

import argparse
import _import
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _mcp(args: argparse.Namespace) -> int:
    if args.action == "serve":
        if args.transport != "stdio":
            print(f"error: unsupported MCP transport: {args.transport}", file=sys.stderr)
            return 2
        return _import.load_module("mcp_server", HERE / "mcp_server.py").main()
    client = _import.load_module("mcp_client", HERE / "mcp_client.py")
    try:
        if args.action == "discover":
            for tool in client.discover(args.server, args.config):
                print(tool["name"])
            return 0
        if args.action == "call":
            result = client.call(args.server, args.tool, json.loads(args.args),
                                 args.config)
            ledger = _import.load_module("mcp_ledger", HERE / "mcp_ledger.py")
            ledger.append({
                "schema_version": 1, "run_id": "mcp-cli",
                "type": "mcp_call",
                "payload": {"server": args.server, "tool": args.tool,
                            "result": result},
            }, os.environ.get("AGENT_LEDGER"))
            print(result)
            return 0
    except (KeyError, OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print("error: unknown MCP action", file=sys.stderr)
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(prog="wa")
    commands = parser.add_subparsers(dest="command", required=True)
    mcp = commands.add_parser("mcp")
    mcp_actions = mcp.add_subparsers(dest="action", required=True)
    serve = mcp_actions.add_parser("serve")
    serve.add_argument("--transport", default="stdio")
    discover = mcp_actions.add_parser("discover")
    discover.add_argument("--server", required=True)
    discover.add_argument("--config")
    call = mcp_actions.add_parser("call")
    call.add_argument("--server", required=True)
    call.add_argument("--tool", required=True)
    call.add_argument("--args", default="{}")
    call.add_argument("--config")
    args = parser.parse_args()
    if args.command == "mcp":
        return _mcp(args)
    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
