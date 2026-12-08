"""MCP client (APS-FEATURES-001 Phase 2) — stdlib only.

Supports stdio and streamable HTTP. Stdio sessions send `initialize`
before tools/list or tools/call. Config: .agent/config/mcp.json.
"""
from __future__ import annotations

import argparse
import _import
import json
import select
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_CONFIG = HERE.parent / "config" / "mcp.json"
PROTOCOL_VERSION = "2026-07-28"


def _version() -> str:
    vf = HERE.parent / "VERSION"
    return vf.read_text(encoding="utf-8").strip() if vf.is_file() else "unknown"


class McpClient:
    """Initialize-aware MCP stdio client."""

    def __init__(self, command: list[str], request_timeout_s: float = 30.0) -> None:
        self._proc = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True)
        self._next_id = 0
        self._request_timeout_s = request_timeout_s
        self._initialized = False

    def __enter__(self) -> "McpClient":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()

    def _request(self, method: str, params: dict | None = None) -> dict:
        if self._proc.stdin is None or self._proc.stdout is None:
            raise RuntimeError("MCP client is not connected")
        self._next_id += 1
        msg_id = self._next_id
        request = {"jsonrpc": "2.0", "id": msg_id, "method": method}
        if params is not None:
            request["params"] = params
        self._proc.stdin.write(json.dumps(request) + "\n")
        self._proc.stdin.flush()
        # A wedged server must not hang the session forever (audit 2,
        # finding 6): the HTTP transport already timed out via urlopen.
        ready, _, _ = select.select([self._proc.stdout], [], [],
                                    self._request_timeout_s)
        if not ready:
            # A server that died mid-session must not wait out the timeout:
            # the pipe is at EOF, so report it immediately.
            if self._proc.poll() is not None:
                raise RuntimeError(
                    f"MCP server exited with {self._proc.returncode}")
            raise RuntimeError(
                f"MCP request timed out after {self._request_timeout_s}s")
        line = self._proc.stdout.readline()
        if not line:
            raise RuntimeError(f"MCP server closed before {method}")
        response = json.loads(line)
        if response.get("id") != msg_id:
            raise RuntimeError(f"MCP response id mismatch for {method}")
        if "error" in response:
            raise RuntimeError(f"{method}: {response['error']}")
        return response.get("result", {})

    def initialize(self) -> dict:
        result = self._request("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "workspacealpha", "version": _version()},
        })
        if result.get("protocolVersion") != PROTOCOL_VERSION:
            raise RuntimeError("unsupported MCP protocol version")
        self._initialized = True
        return result

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            self.initialize()

    def list_tools(self) -> list[dict]:
        self._ensure_initialized()
        return list(self._request("tools/list").get("tools", []))

    def call_tool(self, name: str, arguments: dict) -> str:
        self._ensure_initialized()
        result = self._request("tools/call", {"name": name, "arguments": arguments})
        content = result.get("content") or []
        return str(content[0].get("text", "")) if content else ""

    def close(self) -> None:
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5)
        for stream in (self._proc.stdin, self._proc.stdout, self._proc.stderr):
            if stream is not None and not stream.closed:
                stream.close()


class McpStdioClient(McpClient):
    """Backward-compatible command-plus-args constructor."""

    def __init__(self, command: str, args: list[str]) -> None:
        super().__init__([command, *args])


def load_config(config: Path | str | None = None) -> dict[str, Any]:
    path = Path(config) if config else DEFAULT_CONFIG
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version", 0) < 1:
        raise ValueError(f"{path}: schema_version missing or too old")
    return data


def client_for(server: dict[str, Any], config: Path | str | None = None) -> Any:
    transport = server.get("transport")
    if transport == "stdio":
        return McpClient([server["command"], *server.get("args", [])])
    if transport == "http":
        http = _import.load_module("mcp_http", HERE / "mcp_http.py")
        return http.McpHttpClient(server["url"])
    raise ValueError(f"unsupported MCP transport: {transport}")


def discover(server: str, config: Path | str | None = None) -> list[dict]:
    servers = load_config(config).get("servers", [])
    selected = next((entry for entry in servers if entry.get("name") == server), None)
    if selected is None:
        raise KeyError(f"unknown MCP server: {server}")
    session = client_for(selected, config)
    try:
        tools = session.list_tools()
        for tool in tools:
            tool["_server"] = server
        return tools
    finally:
        session.close()


def call(server: str, tool: str, args: dict,
         config: Path | str | None = None) -> str:
    servers = load_config(config).get("servers", [])
    selected = next((entry for entry in servers if entry.get("name") == server), None)
    if selected is None:
        raise KeyError(f"unknown MCP server: {server}")
    session = client_for(selected, config)
    try:
        return session.call_tool(tool, args)
    finally:
        session.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="stdlib MCP client")
    parser.add_argument("action", choices=("list", "call"))
    parser.add_argument("--server", required=True)
    parser.add_argument("--tool")
    parser.add_argument("--args", default="{}")
    parser.add_argument("--config")
    args = parser.parse_args()
    try:
        if args.action == "list":
            for tool in discover(args.server, args.config):
                print(tool["name"])
            return 0
        if not args.tool:
            print("error: --tool required for call", file=sys.stderr)
            return 1
        print(call(args.server, args.tool, json.loads(args.args), args.config))
        return 0
    except (KeyError, OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
