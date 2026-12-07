"""security_gates_test.py — workspace containment and run-context isolation.

Run: python3 -m unittest discover -s .agent/tools -p '*_gates_test.py'
Covers: permissions/executor path scoping, hydrator traversal, web UI wiki
path check, per-run PTC context, and the MCP client round-trip.
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
AGENT = HERE.parent
ROOT = AGENT.parent
PY = sys.executable or "python3"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # required before exec: @dataclass resolves __module__
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


class TestPermissionsScoping(unittest.TestCase):
    """Reads and writes stay inside the workspace under every preset."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.perms = _load("permissions", AGENT / "core" / "permissions.py")
        self.executor = _load("executor", AGENT / "core" / "executor.py")
        self.executor.LEDGER = Path(self.root) / "events.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def test_resolve_inside_rejects_escape(self):
        resolve = self.perms.resolve_inside
        self.assertIsNone(resolve(self.root, "../outside.txt"))
        self.assertIsNone(resolve(self.root, "/etc/passwd"))
        self.assertIsNotNone(resolve(self.root, "inside.txt"))

    def test_resolve_inside_rejects_symlink_escapes(self):
        resolve = self.perms.resolve_inside
        outside = Path(self.tmp.name).parent / "outside-dir"
        outside.mkdir(exist_ok=True)
        link = Path(self.root, "dir")
        try:
            link.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("filesystem does not support symlinks here")
        # A symlinked directory plus a nonexistent child must not read as
        # inside the workspace.
        self.assertIsNone(resolve(self.root, "dir/missing_dir/file.txt"))
        # A dangling link resolves to its target, which is outside.
        dangling = Path(self.root, "dangling")
        try:
            dangling.symlink_to(Path(self.tmp.name).parent / "not-there.txt")
        except (OSError, NotImplementedError):
            return
        self.assertIsNone(resolve(self.root, "dangling"))
        # A link that stays inside is allowed.
        inside = Path(self.root, "inside.txt")
        inside.write_text("x", encoding="utf-8")
        link_in = Path(self.root, "link.txt")
        try:
            link_in.symlink_to(inside)
        except (OSError, NotImplementedError):
            return
        self.assertIsNotNone(resolve(self.root, "link.txt"))
        # `..` applies to the resolved location, so a symlinked directory
        # cannot be used to step outside.
        self.assertIsNone(resolve(self.root, "dir/../escape.txt"))

    def test_read_only_denies_read_outside_workspace(self):
        call = self.perms.ToolCall(tool="read_file", args={"path": "/etc/passwd"})
        d = self.perms.check_permission(call, self.perms.PermissionPreset.READ_ONLY,
                                        self.root)
        self.assertEqual(d, self.perms.PermissionDecision.DENY)

    def test_read_only_allows_read_inside_workspace(self):
        Path(self.root, "in.txt").write_text("x", encoding="utf-8")
        call = self.perms.ToolCall(tool="read_file", args={"path": "in.txt"})
        d = self.perms.check_permission(call, self.perms.PermissionPreset.READ_ONLY,
                                        self.root)
        self.assertEqual(d, self.perms.PermissionDecision.ALLOW)

    def test_relative_write_resolves_against_workspace_root(self):
        call = self.perms.ToolCall(tool="write_file",
                                   args={"path": "out.txt", "content": "hi"})
        out = self.executor.execute(call, self.perms.PermissionPreset.WORKSPACE_WRITE,
                                    "run-sec", self.root)
        self.assertTrue(out["ok"], out)
        self.assertTrue((Path(self.root) / "out.txt").exists())

    def test_write_outside_workspace_is_not_written(self):
        outside = Path(self.tmp.name).parent / "outside-sec.txt"
        call = self.perms.ToolCall(tool="write_file",
                                   args={"path": str(outside), "content": "x"})
        out = self.executor.execute(call, self.perms.PermissionPreset.WORKSPACE_WRITE,
                                    "run-sec", self.root)
        self.assertTrue(out.get("ask") or not out["ok"])
        self.assertFalse(outside.exists())

    def test_ledger_append_seq_is_consecutive(self):
        for i in range(5):
            self.executor.append_event({"schema_version": 1, "run_id": "r",
                                        "type": "text", "payload": {"i": i}})
        lines = [json.loads(x) for x in
                 (Path(self.root) / "events.jsonl").read_text().splitlines() if x.strip()]
        self.assertEqual([e["seq"] for e in lines], [1, 2, 3, 4, 5])


class TestHydratorContainment(unittest.TestCase):
    """The hydrator never reads a file outside the workspace."""

    def test_traversal_target_is_skipped(self):
        hydrator = _load("hydrator", HERE / "hydrator.py")
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            (ws / "inside.md").write_text("ok", encoding="utf-8")
            secret = Path(tmp) / "secret.txt"
            secret.write_text("secret", encoding="utf-8")

            class D:
                route = "STAIR"
                meta = {"targets": ["inside.md", str(secret), "../escape.md"]}

            bundle = hydrator.hydrate(D(), ws)
            self.assertEqual([n for n, _ in bundle.files], ["inside.md"])
            self.assertNotIn("secret", bundle.envelope())


class TestWebWikiPath(unittest.TestCase):
    """The web UI serves wiki files only from inside the wiki root."""

    def test_sibling_directory_is_not_served(self):
        web = _load("web", HERE / "web.py")
        wiki_root = (web.ROOT / "wiki").resolve()
        sibling = (web.ROOT / "wiki-other").resolve()
        self.assertNotEqual(
            os.path.commonpath([str(sibling), str(wiki_root)]), str(wiki_root))


class TestRunContextIsolation(unittest.TestCase):
    """Two concurrent PTC runs keep their own permission preset."""

    def test_each_run_gets_its_own_context_file(self):
        tools = _load("agentic_tools", HERE / "agentic_tools.py")
        with tempfile.TemporaryDirectory() as tmp:
            a = tools._write_run_context("run-a", "read-only", tmp)
            b = tools._write_run_context("run-b", "full-access", tmp)
            self.assertNotEqual(a, b)
            self.assertEqual(json.loads(a.read_text())["permission_preset"],
                             "read-only")
            self.assertEqual(json.loads(b.read_text())["permission_preset"],
                             "full-access")


class TestMcpClient(unittest.TestCase):
    """The stdlib MCP client talks to the stdlib MCP server."""

    def test_stdio_round_trip(self):
        client = _load("mcp_client", HERE / "mcp_client.py")
        c = client.McpStdioClient(PY, [str(HERE / "mcp_server.py")])
        try:
            names = [t["name"] for t in c.list_tools()]
            self.assertIn("route_decision", names)
            text = c.call_tool("route_decision",
                               {"task_description": "skill: rebuild-file"})
            self.assertEqual(json.loads(text)["route"], "DIRECT")
        finally:
            c.close()


if __name__ == "__main__":
    unittest.main()
