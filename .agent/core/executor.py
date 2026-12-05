"""Executor surface for agent tools (NEXT-001 Phase 3; EP-8 reference impl).

Every ToolCall passes the hook bridge, then permissions.check_permission;
DENY/ASK never execute. Results are journaled to the ledger as tool_call events.
Never raises.

The journal lives in ledger.py; the hook bridge lives in hook_bridge.py. This
module holds only the tool surface: dispatch, permission, journal.
"""

from __future__ import annotations

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


def _load(name: str, path: Path):
    """Import a sibling core module by file path (no package needed)."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # required before exec: dataclasses resolve __module__
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


_HERE = Path(__file__).resolve().parent
_p = _load("permissions", _HERE / "permissions.py")
_l = _load("ledger", _HERE / "ledger.py")
_hb = _load("hook_bridge", _HERE / "hook_bridge.py")

LEDGER = Path(os.environ.get(
    "AGENT_LEDGER",
    Path(__file__).resolve().parents[2] / ".agent" / "ledger" / "events.jsonl"))
TOOL_NAMES = ("read_file", "write_file", "glob", "ripgrep", "run_command")
_SKIP_DIRS = {"node_modules", ".git", "dist", "__pycache__"}


def append_event(event: dict[str, Any]) -> dict[str, Any]:
    """Append ``event`` to the ledger at the executor's ledger path."""
    return _l.append_event(event, LEDGER)


_MAX_READ_CHARS = 2_000_000


def _read_file(path: str, start: int | None, end: int | None) -> str:
    """File text as lines[start:end], 1-based inclusive, open endpoints."""
    # shortcut: files above ~2 MB are truncated at the cap, upgrade when a
    # real consumer needs full huge-file reads
    with open(path, "r", encoding="utf-8") as handle:
        lines = handle.readlines(_MAX_READ_CHARS)
    if start is not None:
        lines = lines[start - 1:]
    if end is not None:
        lines = lines[:end]
    return "".join(lines)


def _glob(pattern: str, workspace_root: str) -> list[str]:
    """Sorted matches of ``pattern`` under root, relative to root."""
    root = Path(workspace_root)
    return sorted(
        str(p.relative_to(root))
        for p in root.glob(pattern)
        if not any(part in _SKIP_DIRS for part in p.parts)
    )


def _ripgrep(pattern: str, search_path: str, workspace_root: str) -> list[dict[str, Any]]:
    """Regex line search under search_path, capped at 200 matches."""
    compiled = re.compile(pattern)
    matches: list[dict[str, Any]] = []
    for dirpath, dirnames, filenames in os.walk(search_path):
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
    """Execute ``call`` under ``preset``; journal; never raise.

    Order: hook first (a configured PreToolUse deny blocks the call), then the
    permission preset, then the tool itself.
    """
    tool, args = call.tool, call.args or {}

    hook = _hb.fire("PreToolUse", tool, args, run_id, LEDGER)
    if hook["decision"] == "deny":
        reason = (hook["reasons"] or ["denied by hook"])[0]
        append_event({"schema_version": 1, "run_id": run_id,
                      "type": "hook_denied",
                      "payload": {"event": "PreToolUse", "tool": tool,
                                  "reason": reason}})
        return {"ok": False, "denied": True, "reason": reason}
    if hook["decision"] == "ask":
        reason = (hook["reasons"] or ["requires approval"])[0]
        append_event({"schema_version": 1, "run_id": run_id,
                      "type": "hook_ask",
                      "payload": {"event": "PreToolUse", "tool": tool,
                                  "reason": reason}})
        return {"ok": False, "ask": True, "reason": reason}
    if hook.get("updatedInput") is not None:
        args = hook["updatedInput"]

    # A hook may rewrite the arguments (updatedInput) — the permission check
    # and the tool must both see the rewritten call.
    effective = _p.ToolCall(tool=tool, args=args)
    decision = _p.check_permission(effective, preset, workspace_root)
    if decision == _p.PermissionDecision.DENY:
        return {"ok": False, "denied": True,
                "reason": f"{tool} denied by preset {preset.value}"}
    if decision == _p.PermissionDecision.ASK:
        return {"ok": False, "ask": True,
                "reason": f"{tool} requires approval under {preset.value}"}

    result: dict[str, Any] = {"ok": True}
    try:
        if tool == "read_file":
            path = _p.resolve_inside(workspace_root, args.get("path", ""))
            if path is None:
                result = {"ok": False, "error": "path outside workspace"}
            else:
                result["text"] = _read_file(path, args.get("start"), args.get("end"))
        elif tool == "write_file":
            target = _p.resolve_inside(workspace_root, args.get("path", ""))
            if target is None:
                result = {"ok": False, "error": "path outside workspace"}
            else:
                path_obj = Path(target)
                path_obj.parent.mkdir(parents=True, exist_ok=True)
                path_obj.write_text(args.get("content", ""), encoding="utf-8")
        elif tool == "glob":
            result["matches"] = _glob(args.get("pattern", ""), workspace_root)
        elif tool == "ripgrep":
            search = _p.resolve_inside(workspace_root, args.get("path", "."))
            if search is None:
                result = {"ok": False, "error": "path outside workspace"}
            else:
                result["matches"] = _ripgrep(args.get("pattern", ""), search, workspace_root)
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
