"""MCP stdio server (NEXT-001 Phase 1) — stdlib-only, protocol 2026-07-28.

Stateless per spec: no initialize handshake required, no sessions. Wire =
newline-delimited JSON-RPC 2.0 over stdin/stdout. Zero dependencies (ADR-0003).

Tools: route_decision, loop_detect, ledger_read — thin adapters over the
existing Python twins so MCP output matches them byte-for-byte.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
AGENT = HERE.parent
PROTOCOL_VERSION = "2026-07-28"


def _load(name: str):
    """Import a sibling tool module by file path (no package needed)."""
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # required before exec: @dataclass resolves __module__
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def _version() -> str:
    vf = AGENT / "VERSION"
    return vf.read_text(encoding="utf-8").strip() if vf.is_file() else "unknown"


def tool_route_decision(task_description: str) -> str:
    """Route a task and return the RouteDecision payload as JSON."""
    router = _load("router")
    return json.dumps(router.route(task_description).to_payload())


def tool_loop_detect(turns: list[dict]) -> str:
    """Detect loop signals over a posted turn list."""
    detector = _load("loop_detector")
    norm = [{k: t.get(k) for k in ("tree_sha", "status", "failure_signature",
                                   "tool", "tool_args", "text")} for t in turns]
    signals = detector.detect(norm)
    return json.dumps({"signals": [{"kind": s.kind, "signal": s.signal,
                                    "detail": s.detail} for s in signals],
                       "worst": detector.worst(signals)})


def tool_ledger_read(run_id: str, limit: int = 50) -> str:
    """Return the last ``limit`` ledger events for ``run_id`` (oldest first)."""
    ledger = AGENT / "ledger" / "events.jsonl"
    if not ledger.is_file():
        return "[]"
    found = []
    for line in ledger.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("run_id") == run_id:
            found.append(ev)
    return json.dumps(found[-limit:] if limit > 0 else found)


TOOLS = [
    {"name": "route_decision",
     "description": "Classify a task; returns the typed RouteDecision payload.",
     "inputSchema": {"type": "object", "required": ["task_description"],
                     "properties": {"task_description": {"type": "string"}}}},
    {"name": "loop_detect",
     "description": "Detect stagnation/failure/repetition/intent-gap signals over turns.",
     "inputSchema": {"type": "object", "required": ["turns"],
                     "properties": {"turns": {"type": "array",
                                              "items": {"type": "object"}}}}},
    {"name": "ledger_read",
     "description": "Read the last N ledger events for a run.",
     "inputSchema": {"type": "object", "required": ["run_id"],
                     "properties": {"run_id": {"type": "string"},
                                    "limit": {"type": "integer", "default": 50}}}},
]


def _dispatch_tool(name: str, args: dict) -> str:
    if name == "route_decision":
        return tool_route_decision(str(args.get("task_description", "")))
    if name == "loop_detect":
        return tool_loop_detect(list(args.get("turns", [])))
    if name == "ledger_read":
        return tool_ledger_read(str(args.get("run_id", "")), int(args.get("limit", 50)))
    raise KeyError(name)


def _result(msg_id: Any, payload: Any) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": payload})


def _error(msg_id: Any, code: int, message: str) -> str:
    return json.dumps({"jsonrpc": "2.0", "id": msg_id,
                       "error": {"code": code, "message": message}})


def handle(msg: dict) -> str | None:
    """Handle one JSON-RPC message; None for notifications (no id)."""
    method = str(msg.get("method", ""))
    msg_id = msg.get("id")
    params = msg.get("params") or {}
    if msg_id is None:
        return None  # notification — spec: no response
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
            text = _dispatch_tool(str(params.get("name", "")),
                                  dict(params.get("arguments") or {}))
        except KeyError:
            return _error(msg_id, -32602, f"unknown tool: {params.get('name')}")
        return _result(msg_id, {"content": [{"type": "text", "text": text}]})
    return _error(msg_id, -32601, f"method not found: {method}")


def main() -> int:
    """Serve newline-delimited JSON-RPC over stdin/stdout until EOF."""
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            sys.stdout.write(_error(None, -32700, f"parse error: {exc}") + "\n")
            sys.stdout.flush()
            continue
        out = handle(msg if isinstance(msg, dict) else {})
        if out is not None:
            sys.stdout.write(out + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
