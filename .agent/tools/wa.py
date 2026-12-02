"""wa — WorkspaceAlpha CLI dispatcher (stdlib only).

Phase 1 exposes `mcp serve`; later phases add discovery and replay.
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _mcp(args: argparse.Namespace) -> int:
    if args.action != "serve":
        print("error: wa mcp requires the serve action", file=sys.stderr)
        return 2
    if args.transport != "stdio":
        print(f"error: unsupported MCP transport: {args.transport}", file=sys.stderr)
        return 2
    return _load("mcp_server").main()


def main() -> int:
    parser = argparse.ArgumentParser(prog="wa")
    commands = parser.add_subparsers(dest="command", required=True)
    mcp = commands.add_parser("mcp")
    mcp_actions = mcp.add_subparsers(dest="action", required=True)
    serve = mcp_actions.add_parser("serve")
    serve.add_argument("--transport", default="stdio")
    args = parser.parse_args()
    if args.command == "mcp":
        return _mcp(args)
    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
