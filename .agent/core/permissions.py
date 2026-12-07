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
# Machine-managed stores: the edit protocol and the framework's own writers
# are their only mutation paths (constitution rules 1/3). write_file never
# touches them even under workspace-write; a human edits them through the
# journal, not through a tool call.
PROTECTED_DIRS = (".agent/ledger", ".agent/logs", ".agent/state", ".agent/runs",
                  ".agent/registry", ".agent/config", ".git")


def is_protected_path(workspace_root: str, target: str) -> bool:
    """True when ``target`` resolves into a machine-managed store."""
    resolved = resolve_inside(workspace_root, target)
    if resolved is None:
        return False  # outside the workspace: not a protected-path question
    rel = os.path.relpath(resolved, os.path.realpath(workspace_root))
    rel = rel.replace(os.sep, "/")
    if rel == ".." or rel.startswith("../"):
        return False
    return any(rel == d or rel.startswith(d + "/") for d in PROTECTED_DIRS)


@dataclass
class ToolCall:
    """A single tool invocation requested by the agent."""

    tool: str
    args: dict


def resolve_inside(workspace_root: str, candidate: str) -> str | None:
    """Resolve ``candidate`` against the workspace; None when it escapes.

    os.path.realpath is non-strict: it resolves symlinks component by
    component and returns the resolved path even when the final target does
    not exist yet. A link inside the workspace pointing outside therefore
    resolves outside and is rejected — including a dangling link (whose
    target does not exist yet). `..` applies to the resolved location, so a
    symlinked directory cannot be used to step outside the workspace.
    """
    real_root = os.path.realpath(workspace_root)
    abs_path = os.path.join(real_root, candidate)
    real_path = os.path.realpath(abs_path)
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
        if is_protected_path(workspace_root, target):
            return PermissionDecision.DENY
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
            "machine-managed stores (ledger/logs/state/runs/registry/config/.git) "
            "denied, out-of-workspace writes and commands ask"
        ),
        PermissionPreset.FULL_ACCESS: "full-access: all tools allowed",
    }
    return summaries[preset]
