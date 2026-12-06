"""agentic_tools — the PTC script API (NEXT-001 Phase 4).

Scripts written by the model import `call` from here. Every call dispatches
through the executor (permission preset checked first); only the script's
return value ever reaches the model (Anthropic code-execution pattern).
The offline boundary is the best-effort AST gate plus the stripped child env
— not a sandbox; the preset and host OS remain the real boundary, and the
timeout is the only resource guard (no memory cap: RLIMIT_AS aborted children
on Android). shortcut: no rlimit, upgrade when a real consumer needs it.
"""

from __future__ import annotations

import ast
import _import
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
_e = _import.load_module(
    "executor", HERE.parent / "core" / "executor.py")

Preset = _e._p.PermissionPreset
ToolCall = _e._p.ToolCall

DEFAULT_TIMEOUT_S = 30
# No memory cap: RLIMIT_AS aborted script children on Android (VA-reserving
# interpreter), so the timeout is the only resource guard. shortcut: no rlimit
# on any platform, upgrade when a real consumer needs bounded memory.

_BLOCKED_IMPORT_ROOTS = ("socket", "urllib", "http", "ftplib", "telnetlib",
                         "smtplib", "asyncio", "subprocess", "importlib")
# Direct routes to the same machinery the import gate blocks.
_BLOCKED_CALL_NAMES = ("__import__", "eval", "exec", "compile")
MAX_SOURCE_CHARS = 200_000


def _validate_script(source: str, preset: Preset) -> str | None:
    """AST gate: reject oversize scripts, network/subprocess imports, and
    the dynamic-import/eval escape hatches.

    Best-effort boundary, not a sandbox: a determined script can still reach
    C-level facilities (getattr chains, ctypes). The operator's preset and
    the host OS remain the real boundary; full-access scripts skip the gate.
    """
    if len(source) > MAX_SOURCE_CHARS:
        return f"script too large: {len(source)} chars"
    if preset == Preset.FULL_ACCESS:
        return None
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return f"syntax error: {exc}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root in _BLOCKED_IMPORT_ROOTS:
                    return f"import blocked under {preset.value}: {alias.name}"
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root in _BLOCKED_IMPORT_ROOTS:
                return f"import blocked under {preset.value}: {node.module}"
        elif isinstance(node, ast.Call):
            func = node.func
            name = func.id if isinstance(func, ast.Name) else (
                func.attr if isinstance(func, ast.Attribute) else "")
            if name in _BLOCKED_CALL_NAMES:
                return f"call blocked under {preset.value}: {name}"
    return None


def _runtime_env(preset: Preset, ctx_path: Path) -> dict[str, str]:
    """Child-process env: inherit, then strip network knobs for offline presets.

    AGENT_LEDGER is inherited so test/CI runs journal to their own ledger.
    AGENT_RUN_CONTEXT points the child at its own run context file.
    """
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    env["AGENT_RUN_CONTEXT"] = str(ctx_path)
    if preset != Preset.FULL_ACCESS:
        # Belt-and-braces: even if an import slipped through the AST gate,
        # the offline env has no proxy/DNS settings.
        env["AGENTIC_OFFLINE"] = "1"
        env.pop("http_proxy", None)
        env.pop("https_proxy", None)
    return env


def _run_child(source: str, run_id: str, preset: Preset,
               workspace_root: str, timeout_s: int, ctx_path: Path) -> dict[str, Any]:
    """Execute the script in a child python3 process; capture the result."""
    header = (
        "import sys, json\n"
        f"sys.path.insert(0, {json.dumps(str(Path(__file__).resolve().parent))})\n"
        "from agentic_tools import call  # noqa: F401 — the script API\n"
        f"_run_id = {json.dumps(run_id)}\n"
    )
    program = header + source
    try:
        proc = subprocess.run(
            [sys.executable, "-c", program],
            input="", capture_output=True, text=True,
            timeout=timeout_s, cwd=workspace_root, env=_runtime_env(preset, ctx_path),
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "ScriptTimeout",
                "reason": f"script exceeded {timeout_s}s"}
    if proc.returncode != 0:
        tail = proc.stderr.strip().splitlines()[-5:]
        return {"ok": False, "error": "ScriptFailed",
                "reason": "\n".join(tail), "exit_code": proc.returncode}
    # The script's stdout is its result: last non-empty line must be JSON.
    out_lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
    if not out_lines:
        return {"ok": False, "error": "ScriptFailed", "reason": "no result printed"}
    try:
        return {"ok": True, "result": json.loads(out_lines[-1])}
    except json.JSONDecodeError:
        return {"ok": False, "error": "ScriptFailed",
                "reason": "final stdout line is not JSON", "stdout": proc.stdout[-2000:]}


def run_script(source: str, preset: str, run_id: str, workspace_root: str,
               timeout_s: int = DEFAULT_TIMEOUT_S) -> dict[str, Any]:
    """Validate + execute a PTC script under ``preset``; journal the lifecycle."""
    resolved = Preset(preset)
    reason = _validate_script(source, resolved)
    if reason:
        _e.append_event({"schema_version": 1, "run_id": run_id,
                         "type": "script_failed",
                         "payload": {"error": "ScriptRejected", "reason": reason}})
        return {"ok": False, "error": "ScriptRejected", "reason": reason}

    _e.append_event({"schema_version": 1, "run_id": run_id, "type": "script_started",
                     "payload": {"preset": preset, "timeout_s": timeout_s}})

    # The child imports agentic_tools itself (header does that) and reads its
    # own run context file; preset enforcement happens in THIS process through
    # the context the executor also reads.
    ctx_path = _write_run_context(run_id, preset, workspace_root)
    started_at = time.monotonic()
    result = _run_child(source, run_id, resolved, workspace_root, timeout_s, ctx_path)
    duration_s = round(time.monotonic() - started_at, 3)

    payload: dict[str, Any] = {"exit_code": 0 if result.get("ok") else 1,
                               "duration_s": duration_s}
    if result.get("ok"):
        payload["result"] = result["result"]
        _e.append_event({"schema_version": 1, "run_id": run_id,
                         "type": "script_completed", "payload": payload})
    else:
        payload["error"] = result.get("error")
        payload["reason"] = result.get("reason")
        _e.append_event({"schema_version": 1, "run_id": run_id,
                         "type": "script_failed", "payload": payload})

    # Close the NEXT-001 loop: the detector consumes this run's lifecycle
    # events and, when it fires, the signal is journaled for loop_detect.
    detector = _import.load_module("loop_detector", HERE / "loop_detector.py")
    detector.persist_signal(run_id,
                            detector.load_script_events(run_id, _e.LEDGER),
                            _e.append_event)
    return result


def _write_run_context(run_id: str, preset: str, workspace_root: str) -> Path:
    """Per-run context file the child's tool API reads.

    One file per run, so two concurrent runs cannot overwrite each other's
    permission preset. state/ is rebuildable, so it holds no durable truth.
    """
    ctx = {"schema_version": 1, "run_id": run_id, "permission_preset": preset,
           "workspace_root": workspace_root}
    path = Path(workspace_root, ".agent", "state", "runs", f"{run_id}.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ctx, indent=2) + "\n", encoding="utf-8")
    return path


def call(name: str, **kwargs: Any) -> Any:
    """The script-facing tool API: dispatch through the executor.

    The child process reads its own run context for run_id/preset/root, so
    every call inside the script is permission-checked exactly like the normal
    flow.
    """
    ctx_path = Path(os.environ["AGENT_RUN_CONTEXT"])
    ctx = json.loads(ctx_path.read_text(encoding="utf-8"))
    return _e.execute(ToolCall(tool=name, args=kwargs),
                      Preset(ctx["permission_preset"]),
                      ctx["run_id"], ctx["workspace_root"])
