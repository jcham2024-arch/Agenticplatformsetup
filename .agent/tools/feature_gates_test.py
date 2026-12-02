"""feature_gates_test.py — NEXT-001 gates: MCP server (P1) + permissions (P3).

Run: python3 -m unittest discover -s .agent/tools -p '*_gates_test.py'
Companion suites: feature_gates_2_test.py (PTC/hooks), feature_gates_3_test.py
(replay/web). Stdlib only; no network.
"""

from __future__ import annotations

import importlib.util
import json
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


class TestMcpServer(unittest.TestCase):
    """Phase 1: tools/call route_decision matches router.py byte-for-byte."""

    def test_tools_list(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({"jsonrpc": "2.0", "id": 1,
                                         "method": "tools/list"}))
        names = [t["name"] for t in resp["result"]["tools"]]
        self.assertEqual(names, ["route_decision", "loop_detect", "memory_query", "ledger_read"])

    def test_initialize_contract(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({"jsonrpc": "2.0", "id": 1,
                                         "method": "initialize"}))
        result = resp["result"]
        self.assertEqual(result["protocolVersion"], "2026-07-28")
        self.assertEqual(result["capabilities"], {"tools": {}})
        self.assertEqual(result["serverInfo"]["name"], "agenticplatformsetup")

    def test_memory_query_reads_tier(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({
            "jsonrpc": "2.0", "id": 2, "method": "tools/call",
            "params": {"name": "memory_query",
                       "arguments": {"tier": "semantic", "query": ""}}}))
        entries = json.loads(resp["result"]["content"][0]["text"])
        self.assertTrue(entries)
        self.assertTrue(all(entry["tier"] == "semantic" for entry in entries))

    def test_memory_query_rejects_unknown_tier(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "memory_query",
                       "arguments": {"tier": "other", "query": "x"}}}))
        self.assertEqual(resp["error"]["code"], -32602)

    def test_loop_detect_accepts_session_id(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({
            "jsonrpc": "2.0", "id": 4, "method": "tools/call",
            "params": {"name": "loop_detect",
                       "arguments": {"session_id": "missing-session"}}}))
        self.assertIsNone(json.loads(resp["result"]["content"][0]["text"]))

    def test_unknown_tool_returns_invalid_params(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({
            "jsonrpc": "2.0", "id": 5, "method": "tools/call",
            "params": {"name": "missing", "arguments": {}}}))
        self.assertEqual(resp["error"]["code"], -32602)

    def test_unknown_method_returns_method_not_found(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({
            "jsonrpc": "2.0", "id": 6, "method": "missing"}))
        self.assertEqual(resp["error"]["code"], -32601)

    def test_parse_error_does_not_crash_server(self):
        import subprocess
        proc = subprocess.run(
            [PY, str(HERE / "mcp_server.py")],
            input='not-json\n{"jsonrpc":"2.0","id":2,"method":"ping"}\n',
            capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 0)
        lines = [json.loads(line) for line in proc.stdout.splitlines() if line]
        self.assertEqual(lines[0]["error"]["code"], -32700)
        self.assertEqual(lines[1]["result"], {})

    def test_ledger_read_rejects_non_integer_limit(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({
            "jsonrpc": "2.0", "id": 7, "method": "tools/call",
            "params": {"name": "ledger_read",
                       "arguments": {"run_id": "x", "limit": 1.5}}}))
        self.assertEqual(resp["error"]["code"], -32602)

    def test_route_decision_matches_router(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        router = _load("router", HERE / "router.py")
        resp = json.loads(server.handle({
            "jsonrpc": "2.0", "id": 2, "method": "tools/call",
            "params": {"name": "route_decision",
                       "arguments": {"task_description": "skill: rebuild-file"}}}))
        text = resp["result"]["content"][0]["text"]
        self.assertEqual(json.loads(text),
                         router.route("skill: rebuild-file").to_payload())

    def test_stateless_no_initialize_required(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        resp = json.loads(server.handle({"jsonrpc": "2.0", "id": 1,
                                         "method": "tools/call",
                                         "params": {"name": "ledger_read",
                                                    "arguments": {"run_id": "nope"}}}))
        self.assertEqual(json.loads(resp["result"]["content"][0]["text"]), [])

    def test_notification_gets_no_response(self):
        server = _load("mcp_server", HERE / "mcp_server.py")
        self.assertIsNone(server.handle({"jsonrpc": "2.0", "method": "notify/x"}))


class TestPermissionsExecutor(unittest.TestCase):
    """Phase 3: presets enforced at dispatch; ledger journaled."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.perms = _load("permissions", AGENT / "core" / "permissions.py")
        self.executor = _load("executor", AGENT / "core" / "executor.py")
        self.executor.LEDGER = Path(self.root) / "events.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def test_read_only_denies_write(self):
        call = self.perms.ToolCall(tool="write_file",
                                   args={"path": f"{self.root}/x.txt", "content": "hi"})
        d = self.perms.check_permission(call, self.perms.PermissionPreset.READ_ONLY,
                                        self.root)
        self.assertEqual(d, self.perms.PermissionDecision.DENY)
        out = self.executor.execute(call, self.perms.PermissionPreset.READ_ONLY,
                                    "run-p3", self.root)
        self.assertFalse(out["ok"])
        self.assertTrue(out["denied"])
        self.assertFalse((Path(self.root) / "x.txt").exists())

    def test_workspace_write_asks_outside(self):
        call = self.perms.ToolCall(tool="write_file",
                                   args={"path": "/etc/passwd", "content": "x"})
        d = self.perms.check_permission(call, self.perms.PermissionPreset.WORKSPACE_WRITE,
                                        self.root)
        self.assertEqual(d, self.perms.PermissionDecision.ASK)
        out = self.executor.execute(call, self.perms.PermissionPreset.WORKSPACE_WRITE,
                                    "run-p3", self.root)
        self.assertTrue(out.get("ask"))

    def test_workspace_write_allows_inside(self):
        call = self.perms.ToolCall(tool="write_file",
                                   args={"path": f"{self.root}/ok.txt", "content": "ok"})
        out = self.executor.execute(call, self.perms.PermissionPreset.WORKSPACE_WRITE,
                                    "run-p3", self.root)
        self.assertTrue(out["ok"])
        self.assertTrue((Path(self.root) / "ok.txt").is_file())

    def test_full_access_allows_command(self):
        call = self.perms.ToolCall(tool="run_command",
                                   args={"cmd": PY, "args": ["-c", "print('hi')"]})
        out = self.executor.execute(call, self.perms.PermissionPreset.FULL_ACCESS,
                                    "run-p3", self.root)
        self.assertTrue(out["ok"])
        self.assertIn("hi", out["stdout"])


if __name__ == "__main__":
    unittest.main()
