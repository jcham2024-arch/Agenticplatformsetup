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
# Read tools that take a path argument — scoped to the workspace.
_PATH_READ_TOOLS = ("read_file", "ripgrep")


@dataclass
class ToolCall:
    """A single tool invocation requested by the agent."""

    tool: str
    args: dict


def resolve_inside(workspace_root: str, candidate: str) -> str | None:
    """Resolve ``candidate`` against the workspace; None when it escapes.

    Symlinks are resolved before the check. A target that does not exist yet
    is checked through its nearest existing parent, so a new file inside the
    workspace passes and one outside fails.
    """
    real_root = os.path.realpath(workspace_root)
    abs_path = os.path.abspath(os.path.join(real_root, candidate))
    real_path = os.path.realpath(abs_path)
    if not os.path.exists(abs_path):
        parent = os.path.realpath(os.path.dirname(abs_path))
        real_path = os.path.join(parent, os.path.basename(abs_path))
    try:
        inside = os.path.commonpath([real_path, real_root]) == real_root
    except ValueError:
        inside = False
    return real_path if inside else None


def check_permission(
    call: ToolCall, preset: PermissionPreset, workspace_root: str
) -> PermissionDecision:
    """Return the permission decision for ``call`` under ``preset``."""
    if preset == PermissionPreset.FULL_ACCESS:
        return PermissionDecision.ALLOW

    args = call.args if isinstance(call.args, dict) else {}

    if preset == PermissionPreset.READ_ONLY:
        if call.tool in _WRITE_TOOLS:
            return PermissionDecision.DENY
        if call.tool in _PATH_READ_TOOLS:
            target = args.get("path", ".")
            if not isinstance(target, str) or resolve_inside(workspace_root, target) is None:
                return PermissionDecision.DENY
        return PermissionDecision.ALLOW

    # WORKSPACE_WRITE
    if call.tool in _READ_TOOLS:
        if call.tool in _PATH_READ_TOOLS:
            target = args.get("path", ".")
            if not isinstance(target, str) or resolve_inside(workspace_root, target) is None:
                return PermissionDecision.DENY
        return PermissionDecision.ALLOW
    if call.tool == "run_command":
        return PermissionDecision.ASK
    if call.tool == "write_file":
        target = args.get("path") if isinstance(call.args, dict) else None
        if not isinstance(target, str) or not target:
            return PermissionDecision.ASK
        if resolve_inside(workspace_root, target) is not None:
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
