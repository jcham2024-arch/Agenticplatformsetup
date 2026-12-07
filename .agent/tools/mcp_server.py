"""MCP stdio server (APS-FEATURES-001 Phase 1) — stdlib only.

Protocol 2026-07-28: newline-delimited JSON-RPC 2.0 over stdin/stdout.
Request-shape rules: jsonrpc must be "2.0", a message without an id is a
notification, "id": null is invalid, params/arguments must be objects.
"""
from __future__ import annotations

import _import
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
AGENT = HERE.parent
PROTOCOL_VERSION = "2026-07-28"
LEDGER = AGENT / "ledger" / "events.jsonl"


def _version() -> str:
    vf = AGENT / "VERSION"
    return vf.read_text(encoding="utf-8").strip() if vf.is_file() else "unknown"


def tool_route_decision(task_description: str) -> dict[str, Any]:
    router = _import.load_module("router", HERE / "router.py")
    return router.route(task_description).to_payload()


def tool_loop_detect(session_id: str) -> dict[str, Any] | None:
    """Return a persisted signal for a session, or null when none exists."""
    if not session_id or not LEDGER.is_file():
        return None
    events = []
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("run_id") == session_id and event.get("type") == "loop_signal":
            events.append(event)
    if not events:
        return None
    payload = events[-1].get("payload") or {}
    return payload if isinstance(payload, dict) else None


def tool_memory_query(tier: str, query: str = "") -> list[dict[str, Any]]:
    memory = _import.load_module("memory", HERE / "memory.py")
    return memory.query(tier, query)


def tool_ledger_read(run_id: str, limit: int = 10) -> list[dict[str, Any]]:
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("limit must be a positive integer")
    if not LEDGER.is_file():
        return []
    found = []
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("run_id") == run_id:
            found.append(event)
    return found[-limit:]


TOOLS = [
    {"name": "route_decision",
     "description": "Classify a task; return the typed RouteDecision payload.",
     "inputSchema": {"type": "object", "required": ["task_description"],
                     "properties": {"task_description": {"type": "string"}}}},
    {"name": "loop_detect",
     "description": "Return the persisted loop signal for a session, or null.",
     "inputSchema": {"type": "object", "required": ["session_id"],
                     "properties": {"session_id": {"type": "string"}}}},
    {"name": "memory_query",
     "description": "Query working, episodic, or semantic memory.",
     "inputSchema": {"type": "object", "required": ["tier", "query"],
                     "properties": {"tier": {"type": "string",
                                             "enum": ["working", "episodic", "semantic"]},
                                    "query": {"type": "string"}}}},
    {"name": "ledger_read",
     "description": "Read the last N ledger events for a run.",
     "inputSchema": {"type": "object", "required": ["run_id"],
                     "properties": {"run_id": {"type": "string"},
                                    "limit": {"type": "integer", "default": 10}}}},
]


class UnknownTool(KeyError):
    """Unknown tool name (JSON-RPC -32602). A KeyError raised *inside* a tool
    falls through to the broad -32603 catch instead."""


def _required_string(args: dict, name: str) -> str:
    """Required string field; raises ValueError (-> -32602) when missing."""
    value = args.get(name)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _dispatch_tool(name: str, args: dict) -> Any:
    if name == "route_decision":
        return tool_route_decision(_required_string(args, "task_description"))
    if name == "loop_detect":
        return tool_loop_detect(_required_string(args, "session_id"))
    if name == "memory_query":
        tier = _required_string(args, "tier")
        query = args.get("query")
        if not isinstance(query, str):
            raise ValueError("query must be a string")
        return tool_memory_query(tier, query)
    if name == "ledger_read":
        limit = args.get("limit", 10)
        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("limit must be a positive integer")
        return tool_ledger_read(_required_string(args, "run_id"), limit)
    raise UnknownTool(name)


def _result(msg_id: Any, payload: Any) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": payload})


def _error(msg_id: Any, code: int, message: str) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": msg_id,
                       "error": {"code": code, "message": message}})


def handle(msg: dict) -> str | None:
    """Handle one JSON-RPC message; None for notifications."""
    if msg is None or not isinstance(msg, dict):
        return _error(None, -32600, "invalid request")
    if msg.get("jsonrpc") != "2.0":
        return _error(msg.get("id"), -32600, "invalid request")
    method = str(msg.get("method", ""))
    if "id" not in msg:
        return None  # a notification carries no id
    msg_id = msg.get("id")
    if msg_id is None:
        return _error(None, -32600, "invalid request")
    params = msg.get("params") or {}
    if not isinstance(params, dict):
        return _error(msg_id, -32602, "params must be an object")
    if method == "initialize":
        return _result(msg_id, {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "agenticplatformsetup", "version": _version()},
        })
    if method == "ping":
        return _result(msg_id, {})
    if method == "tools/list":
        return _result(msg_id, {"tools": TOOLS})
    if method == "tools/call":
        try:
            args = params.get("arguments") or {}
            if not isinstance(args, dict):
                return _error(msg_id, -32602, "arguments must be an object")
            value = _dispatch_tool(str(params.get("name", "")), dict(args))
        except UnknownTool:
            return _error(msg_id, -32602, f"unknown tool: {params.get('name')}")
        except (TypeError, ValueError) as exc:
            return _error(msg_id, -32602, str(exc))
        except Exception as exc:  # a tool fault must not end the stdio session
            return _error(msg_id, -32603, f"internal error: {exc}")
        return _result(msg_id, {"content": [{"type": "text", "text": json.dumps(value)}]})
    return _error(msg_id, -32601, f"method not found: {method}")


def main() -> int:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            sys.stdout.write(_error(None, -32700, f"parse error: {exc}") + "\n")
            sys.stdout.flush()
            continue
        out = handle(msg)  # handle() rejects non-object messages itself
        if out is not None:
            sys.stdout.write(out + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
