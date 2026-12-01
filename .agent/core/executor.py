"""Executor surface for agent tools (NEXT-001 Phase 3; EP-8 reference impl).

Every ToolCall passes permissions.check_permission first; DENY/ASK never
execute. Results are journaled to the ledger as tool_call events. Never raises.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_spec = importlib.util.spec_from_file_location(
    "permissions", Path(__file__).resolve().parent / "permissions.py")
_p = importlib.util.module_from_spec(_spec)
sys.modules["permissions"] = _p  # required before exec: @dataclass resolves __module__
_spec.loader.exec_module(_p)  # type: ignore[union-attr]

LEDGER = Path(os.environ.get(
    "AGENT_LEDGER",
    Path(__file__).resolve().parents[2] / ".agent" / "ledger" / "events.jsonl"))
TOOL_NAMES = ("read_file", "write_file", "glob", "ripgrep", "run_command")
_SKIP_DIRS = {"node_modules", ".git", "dist", "__pycache__"}


def append_event(event: dict) -> None:
    """Append ``event`` to the JSONL ledger, filling seq/ts/id."""
    seq = 1
    if LEDGER.exists():
        last: dict | None = None
        with LEDGER.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    try:
                        last = json.loads(line)
                    except json.JSONDecodeError:
                        continue
        if isinstance(last, dict):
            try:
                seq = int(last.get("seq", 0)) + 1
            except (TypeError, ValueError):
                seq = 1
    event.setdefault("id", uuid.uuid4().hex)
    event.setdefault("schema_version", 1)
    event["seq"] = seq
    event["ts"] = datetime.now(timezone.utc).isoformat()
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event) + "\n")


def _read_file(path: str, start: int | None, end: int | None) -> str:
    """File text as lines[start:end], 1-based inclusive, open endpoints."""
    with open(path, "r", encoding="utf-8") as handle:
        lines = handle.readlines()
    if start is not None:
        lines = lines[start - 1:]
    if end is not None:
        lines = lines[:end]
    return "".join(lines)


def _glob(pattern: str, workspace_root: str) -> list[str]:
    """Sorted matches of ``pattern`` under root, relative to root."""
    root = Path(workspace_root)
    return sorted(str(p.relative_to(root)) for p in root.glob(pattern))


def _ripgrep(pattern: str, search_path: str, workspace_root: str) -> list[dict[str, Any]]:
    """Regex line search under root/search_path, capped at 200 matches."""
    compiled = re.compile(pattern)
    matches: list[dict[str, Any]] = []
    base = os.path.join(workspace_root, search_path)
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS]
        for name in filenames:
            full = os.path.join(dirpath, name)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as handle:
                    for lineno, line in enumerate(handle, 1):
                        if compiled.search(line):
                            matches.append({"path": os.path.relpath(full, workspace_root),
                                            "line": lineno, "text": line.rstrip("\n")})
                            if len(matches) >= 200:
                                return matches
            except OSError:
                continue
    return matches


def execute(call: "_p.ToolCall", preset: "_p.PermissionPreset", run_id: str,
            workspace_root: str) -> dict[str, Any]:
    """Execute ``call`` under ``preset``; journal; never raise."""
    decision = _p.check_permission(call, preset, workspace_root)
    if decision == _p.PermissionDecision.DENY:
        return {"ok": False, "denied": True,
                "reason": f"{call.tool} denied by preset {preset.value}"}
    if decision == _p.PermissionDecision.ASK:
        return {"ok": False, "ask": True,
                "reason": f"{call.tool} requires approval under {preset.value}"}

    tool, args = call.tool, call.args or {}
    result: dict[str, Any] = {"ok": True}
    try:
        if tool == "read_file":
            result["text"] = _read_file(args.get("path", ""), args.get("start"), args.get("end"))
        elif tool == "write_file":
            target = Path(args.get("path", ""))
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(args.get("content", ""), encoding="utf-8")
        elif tool == "glob":
            result["matches"] = _glob(args.get("pattern", ""), workspace_root)
        elif tool == "ripgrep":
            result["matches"] = _ripgrep(args.get("pattern", ""), args.get("path", "."), workspace_root)
        elif tool == "run_command":
            proc = subprocess.run([args.get("cmd", ""), *args.get("args", [])],
                                  capture_output=True, text=True, timeout=30,
                                  cwd=workspace_root)  # never shell=True
            result["exit_code"] = proc.returncode
            result["stdout"], result["stderr"] = proc.stdout, proc.stderr
        else:
            result = {"ok": False, "error": f"unknown tool {tool}"}
    except Exception as exc:  # never raise — the caller is the model surface
        result = {"ok": False, "error": str(exc)}

    payload: dict[str, Any] = {"tool": tool, "args": args, "ok": bool(result.get("ok"))}
    for key in ("exit_code", "error"):
        if key in result:
            payload[key] = result[key]
    append_event({"schema_version": 1, "run_id": run_id, "type": "tool_call",
                  "payload": payload})
    return result
