"""Permission presets and tool-call gating (NEXT-001 Phase 3; EP-8).

Presets make constitution rules enforced at dispatch time, not advisory.
OS-level sandboxes (Seatbelt/bwrap/seccomp) are out of scope offline —
enforcement happens at the tool-dispatch layer (executor.py).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import os


class PermissionPreset(str, Enum):
    """Presets governing which tools run under which conditions."""

    READ_ONLY = "read-only"
    WORKSPACE_WRITE = "workspace-write"
    FULL_ACCESS = "full-access"


class PermissionDecision(str, Enum):
    """Outcome of a permission check."""

    ALLOW = "allow"
    DENY = "deny"
    ASK = "ask"


_READ_TOOLS = ("read_file", "glob", "ripgrep")
_WRITE_TOOLS = ("write_file", "run_command")


@dataclass
class ToolCall:
    """A single tool invocation requested by the agent."""

    tool: str
    args: dict


def _inside_workspace(path: str, workspace_root: str) -> bool:
    """True if realpath(path) is inside realpath(workspace_root)."""
    real_root = os.path.realpath(workspace_root)
    real_path = os.path.realpath(path)
    try:
        return os.path.commonpath([real_path, real_root]) == real_root
    except ValueError:
        return False


def check_permission(
    call: ToolCall, preset: PermissionPreset, workspace_root: str
) -> PermissionDecision:
    """Return the permission decision for ``call`` under ``preset``."""
    if preset == PermissionPreset.FULL_ACCESS:
        return PermissionDecision.ALLOW

    if preset == PermissionPreset.READ_ONLY:
        if call.tool in _WRITE_TOOLS:
            return PermissionDecision.DENY
        return PermissionDecision.ALLOW

    # WORKSPACE_WRITE
    if call.tool in _READ_TOOLS:
        return PermissionDecision.ALLOW
    if call.tool == "run_command":
        return PermissionDecision.ASK
    if call.tool == "write_file":
        target = call.args.get("path") if isinstance(call.args, dict) else None
        if not isinstance(target, str) or not target:
            return PermissionDecision.ASK
        if _inside_workspace(target, workspace_root):
            return PermissionDecision.ALLOW
        return PermissionDecision.ASK
    return PermissionDecision.ALLOW


def describe(preset: PermissionPreset) -> str:
    """Human-readable one-line summary of ``preset``."""
    summaries = {
        PermissionPreset.READ_ONLY: "read-only: read tools allowed, write tools denied",
        PermissionPreset.WORKSPACE_WRITE: (
            "workspace-write: reads allowed, in-workspace writes allowed, "
            "out-of-workspace writes and commands ask"
        ),
        PermissionPreset.FULL_ACCESS: "full-access: all tools allowed",
    }
    return summaries[preset]
