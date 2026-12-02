"""Hook registry (NEXT-001 Phase 5; Claude Code-style decision schema).

Real decision schema (verified against code.claude.com/docs/en/hooks):
{"hookSpecificOutput": {"hookEventName": ..., "permissionDecision":
"allow"|"deny"|"ask", "permissionDecisionReason": str, "updatedInput": {...}}}
Precedence: deny > ask > allow. Hook failures never raise.

This module has no dependency on the executor: the executor imports the
registry and journals the outcome. Keeping the direction one-way avoids a
circular import and keeps the registry testable on its own.
"""

from __future__ import annotations

import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

CONFIG = Path(__file__).resolve().parents[2] / ".agent" / "config" / "hooks.json"
WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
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

    def _run(self, cmd: str, payload: dict[str, Any], timeout: float) -> Any:
        """Run one hook command; return its parsed decision.

        The command is split into argv — a config value like
        "python3 hook.py" is a command line, not one path. It runs with the
        workspace root as cwd, so a relative script path resolves. A non-zero
        exit is a failure, never read as an allow.
        """
        argv = shlex.split(cmd)
        if not argv:
            raise ValueError("empty hook command")
        try:
            proc = subprocess.run(argv, input=json.dumps(payload),
                                  capture_output=True, text=True,
                                  timeout=timeout, cwd=str(WORKSPACE_ROOT))
        except OSError:
            # No shebang support (Termux has no /usr/bin/env) or not
            # executable: run a Python script through this interpreter. The
            # script may be the command itself or an argument after it.
            idx = next((i for i, a in enumerate(argv) if a.endswith(".py")), None)
            if idx is None:
                raise
            proc = subprocess.run([sys.executable, argv[idx], *argv[idx + 1:]],
                                  input=json.dumps(payload),
                                  capture_output=True, text=True,
                                  timeout=timeout, cwd=str(WORKSPACE_ROOT))
        if proc.returncode != 0:
            raise RuntimeError(f"exit {proc.returncode}: {proc.stderr.strip()[:200]}")
        return json.loads(proc.stdout) if proc.stdout.strip() else {}

    def fire(self, event: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Fire matching hooks; aggregate decisions; never raise.

        Returns the decision, the winning reason, the merged updatedInput,
        and the list of hooks that failed (a failure is never silent — the
        caller journals it).
        """
        decision, reason, updated = "allow", None, None
        failures: list[str] = []
        for hook in self._matching(event, payload):
            try:
                timeout = float(hook.get("timeout", 5))
                out = self._run(str(hook["command"]), payload, timeout)
                d, r, u = _decision_from_output(out)
            except (OSError, ValueError, RuntimeError, json.JSONDecodeError,
                    subprocess.TimeoutExpired, KeyError) as exc:
                # A broken hook must not block the agent, but it must not be
                # invisible either — the caller journals it.
                failures.append(f"{hook.get('command', '?')}: {exc}")
                continue
            if _PRECEDENCE[d] > _PRECEDENCE[decision]:
                decision, reason = d, r or reason
            if u is not None:
                updated = u
        return {"decision": decision, "reasons": [reason] if reason else [],
                "updatedInput": updated, "failures": failures}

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
