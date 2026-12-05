"""HTTP MCP client transport for the APS-FEATURES-001 stdlib client."""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

PROTOCOL_VERSION = "2026-07-28"


def _version() -> str:
    vf = Path(__file__).resolve().parents[1] / "VERSION"
    return vf.read_text(encoding="utf-8").strip() if vf.is_file() else "unknown"


class McpHttpClient:
    """MCP client over streamable HTTP JSON-RPC POST requests."""

    def __init__(self, url: str) -> None:
        self.url = url
        self._next_id = 0
        self._initialized = False

    def _request(self, method: str, params: dict | None = None) -> dict:
        self._next_id += 1
        request = {"jsonrpc": "2.0", "id": self._next_id, "method": method}
        if params is not None:
            request["params"] = params
        body = json.dumps(request).encode("utf-8")
        req = urllib.request.Request(
            self.url, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if "error" in payload:
            raise RuntimeError(f"{method}: {payload['error']}")
        return payload.get("result", {})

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
        result = self._request(
            "tools/call", {"name": name, "arguments": arguments})
        content = result.get("content") or []
        return str(content[0].get("text", "")) if content else ""

    def close(self) -> None:
        return
