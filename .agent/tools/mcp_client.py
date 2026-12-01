"""MCP client (NEXT-001 Phase 2) — stdlib-only, stdio + streamable HTTP.

Discovers tools from any MCP server and records calls. Config:
.agent/config/mcp.json {"schema_version":1,"servers":[...]}.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_CONFIG = HERE.parent / "config" / "mcp.json"
PROTOCOL_VERSION = "2026-07-28"


class McpStdioClient:
    """Client over a server subprocess (newline-delimited JSON-RPC)."""

    def __init__(self, command: str, args: list[str]) -> None:
        self._proc = subprocess.Popen(
            [command, *args], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True)
        self._next_id = 0

    def _send(self, obj: dict) -> None:
        assert self._proc.stdin is not None
        self._proc.stdin.write(json.dumps(obj) + "\n")
        self._proc.stdin.flush()

    def _recv(self) -> dict | None:
        assert self._proc.stdout is not None
        line = self._proc.stdout.readline()
        return json.loads(line) if line.strip() else None

    def _request(self, method: str, params: dict) -> dict:
        self._next_id += 1
        msg_id = self._next_id
        self._send({"jsonrpc": "2.0", "id": msg_id, "method": method, "params": params})
        for _ in range(30):  # skip notifications until our response
            resp = self._recv()
            if resp is None:
                break
            if resp.get("id") == msg_id:
                if "error" in resp:
                    raise RuntimeError(f"{method}: {resp['error']}")
                return resp.get("result", {})
        raise TimeoutError(f"no response for {method}")

    def initialize(self) -> dict:
        return self._request("initialize", {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {}, "clientInfo": {"name": "agenticplatformsetup"},
        })

    def list_tools(self) -> list[dict]:
        return self._request("tools/list", {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict) -> str:
        result = self._request("tools/call", {"name": name, "arguments": arguments})
        return "\n".join(c.get("text", "") for c in result.get("content", []))

    def close(self) -> None:
        if self._proc:
            self._proc.terminate()
            for stream in (self._proc.stdin, self._proc.stdout):
                if stream is not None:
                    stream.close()
            self._proc.wait(timeout=5)
            self._proc = None


class McpHttpClient:
    """Client over streamable HTTP (single JSON-RPC POST per request)."""

    def __init__(self, url: str) -> None:
        self._url = url

    def _post(self, payload: dict) -> dict:
        req = urllib.request.Request(
            self._url, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json",
                     "Accept": "application/json, text/event-stream"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
        if body.lstrip().startswith("event:") or "\ndata:" in body or body.startswith("data:"):
            for line in body.splitlines():
                if line.startswith("data:"):
                    return json.loads(line[5:].strip())
            raise RuntimeError("SSE body without data line")
        return json.loads(body)

    def _request(self, method: str, params: dict) -> dict:
        self._id = getattr(self, "_id", 0) + 1
        resp = self._post({"jsonrpc": "2.0", "id": self._id,
                           "method": method, "params": params})
        if "error" in resp:
            raise RuntimeError(f"{method}: {resp['error']}")
        return resp.get("result", {})

    def list_tools(self) -> list[dict]:
        return self._request("tools/list", {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict) -> str:
        result = self._request("tools/call", {"name": name, "arguments": arguments})
        return "\n".join(c.get("text", "") for c in result.get("content", []))

    def close(self) -> None:  # HTTP: nothing to terminate
        pass


def load_clients(config_path: Path | str | None = None) -> dict[str, Any]:
    """Instantiate clients from config; returns {name: client}."""
    path = Path(config_path) if config_path else DEFAULT_CONFIG
    clients: dict[str, Any] = {}
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return clients
    for server in cfg.get("servers", []):
        name = server.get("name", "")
        if server.get("transport") == "stdio":
            clients[name] = McpStdioClient(server["command"], server.get("args", []))
        elif server.get("transport") == "http":
            clients[name] = McpHttpClient(server["url"])
    return clients


def discover(server: str, config: Path | str | None = None) -> list[dict]:
    """List tools from a configured server; closes the client after."""
    client = load_clients(config)[server]
    try:
        return client.list_tools()
    finally:
        client.close()


def call(server: str, tool: str, args: dict, config: Path | str | None = None) -> str:
    """Call one tool on a configured server; closes the client after."""
    client = load_clients(config)[server]
    try:
        return client.call_tool(tool, args)
    finally:
        client.close()


def main() -> int:
    ap = argparse.ArgumentParser(description="stdlib MCP client")
    ap.add_argument("action", choices=("list", "call"))
    ap.add_argument("--server", required=True)
    ap.add_argument("--tool")
    ap.add_argument("--args", default="{}")
    ap.add_argument("--config")
    args = ap.parse_args()
    if args.action == "list":
        for tool in discover(args.server, args.config):
            print(tool["name"])
        return 0
    if not args.tool:
        print("error: --tool required for call", file=sys.stderr)
        return 1
    print(call(args.server, args.tool, json.loads(args.args), args.config))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
