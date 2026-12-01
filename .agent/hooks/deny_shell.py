#!/usr/bin/env python3
"""Example PreToolUse hook: deny shell commands (read the stdin payload,
return the real Claude Code-style decision JSON)."""

from __future__ import annotations

import json
import sys

payload = json.loads(sys.stdin.read() or "{}")
tool = str(payload.get("tool", ""))
if tool == "run_command":
    out = {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": "run_command is denied by example hook "
                                    "(hooks.json deny_shell.py)",
    }}
else:
    out = {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "allow",
    }}
print(json.dumps(out))
