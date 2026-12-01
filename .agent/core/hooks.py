"""Hook registry (NEXT-001 Phase 5; Claude Code-style decision schema).

Real decision schema (verified against code.claude.com/docs/en/hooks):
{"hookSpecificOutput": {"hookEventName": ..., "permissionDecision":
"allow"|"deny"|"ask", "permissionDecisionReason": str, "updatedInput": {...}}}
Precedence: deny > ask > allow. Hook failures never raise.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


_spec = importlib.util.spec_from_file_location(
    "executor", Path(__file__).resolve().parent / "executor.py")
_e = importlib.util.module_from_spec(_spec)
sys.modules["executor"] = _e  # required before exec: dataclasses resolve __module__
_spec.loader.exec_module(_e)  # type: ignore[union-attr]

CONFIG = Path(__file__).resolve().parents[2] / ".agent" / "config" / "hooks.json"
_PRECEDENCE = {"allow": 0, "ask": 1, "deny": 2}


def _decision_from_output(output: Any) -> tuple[str, str | None, dict | None]:
    """Return (decision, reason, updatedInput) from a hook's parsed stdout."""
    if not isinstance(output, dict):
        return "allow", None, None
    spec = output.get("hookSpecificOutput")
    if isinstance(spec, dict):
        decision = str(spec.get("permissionDecision", "allow")).lower()
        return (decision if decision in _PRECEDENCE else "allow",
                spec.get("permissionDecisionReason"), spec.get("updatedInput"))
    if "permissionDecision" in output:
        decision = str(output["permissionDecision"]).lower()
        return (decision if decision in _PRECEDENCE else "allow",
                output.get("permissionDecisionReason"), output.get("updatedInput"))
    if output.get("decision") == "block":  # universal block shape
        return "deny", output.get("reason"), None
    return "allow", None, None


class HookRegistry:
    """Loads hook definitions and fires them against workspace events."""

    def __init__(self, config_path: Path | str | None = None) -> None:
        self.config_path = Path(config_path) if config_path else CONFIG
        try:
            data = json.loads(self.config_path.read_text(encoding="utf-8"))
            self.hooks: list[dict[str, Any]] = data.get("hooks", [])
        except (OSError, json.JSONDecodeError):
            self.hooks = []

    def _matching(self, event: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
        found = []
        for hook in self.hooks:
            if hook.get("event") != event:
                continue
            matcher = str(hook.get("matcher", "*"))
            if matcher == "*" or matcher in str(payload.get("tool", "")):
                found.append(hook)
        return found

    def fire(self, event: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Fire matching hooks; aggregate decisions; never raise."""
        decision, reason, updated = "allow", None, None
        for hook in self._matching(event, payload):
            try:
                timeout = float(hook.get("timeout", 5))
                cmd = hook["command"]
                try:
                    proc = subprocess.run([cmd], input=json.dumps(payload),
                                          capture_output=True, text=True,
                                          timeout=timeout)
                except OSError:
                    # No shebang support (Termux has no /usr/bin/env) or not
                    # executable: run Python hooks through this interpreter.
                    if cmd.endswith(".py"):
                        proc = subprocess.run([sys.executable, cmd],
                                              input=json.dumps(payload),
                                              capture_output=True, text=True,
                                              timeout=timeout)
                    else:
                        raise
                out = json.loads(proc.stdout) if proc.stdout.strip() else {}
                d, r, u = _decision_from_output(out)
            except (OSError, json.JSONDecodeError, subprocess.TimeoutExpired, KeyError):
                continue  # hook failure = non-blocking allow
            if _PRECEDENCE[d] > _PRECEDENCE[decision]:
                decision, reason = d, r or reason
            if u is not None:
                updated = u
        if decision == "deny":
            _e.append_event({"schema_version": 1, "run_id": payload.get("run_id", "hooks"),
                             "type": "hook_denied",
                             "payload": {"event": event, "reason": reason}})
        return {"decision": decision, "reasons": [reason] if reason else [],
                "updatedInput": updated}

    def fire_session_start(self, run_id: str) -> dict[str, Any]:
        """SessionStart hook: inject context, validate workspace."""
        return self.fire("SessionStart", {"run_id": run_id})


def main() -> int:
    """Quick self-test against ../config/hooks.json if present."""
    registry = HookRegistry()
    print(json.dumps(registry.fire("PreToolUse", {"tool": "write_file",
                                                  "args": {"path": "/tmp/x"}})))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
