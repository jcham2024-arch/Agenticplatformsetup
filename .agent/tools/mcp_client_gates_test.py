"""Phase 2 MCP client and routing gates (APS-FEATURES-001).

Run: python3 -m unittest discover -s .agent/tools -p '*_gates_test.py'
"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PY = sys.executable or "python3"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestMcpClient(unittest.TestCase):
    """Client initializes before tools/list and tools/call."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _config(self) -> Path:
        path = self.root / "mcp.json"
        path.write_text(json.dumps({
            "schema_version": 1,
            "servers": [{
                "name": "local", "transport": "stdio",
                "command": PY, "args": [str(HERE / "mcp_server.py")],
            }],
        }), encoding="utf-8")
        return path

    def test_client_initializes_before_list_tools(self):
        client = _load("mcp_client", HERE / "mcp_client.py")
        with client.McpClient([PY, str(HERE / "mcp_server.py")]) as session:
            tools = session.list_tools()
        self.assertEqual([tool["name"] for tool in tools], [
            "route_decision", "loop_detect", "memory_query", "ledger_read",
        ])

    def test_client_call_tool_returns_text(self):
        client = _load("mcp_client", HERE / "mcp_client.py")
        with client.McpClient([PY, str(HERE / "mcp_server.py")]) as session:
            text = session.call_tool(
                "route_decision", {"task_description": "skill: rebuild-file"})
        self.assertEqual(json.loads(text)["route"], "DIRECT")

    def test_discover_uses_configured_server(self):
        client = _load("mcp_client", HERE / "mcp_client.py")
        tools = client.discover("local", self._config())
        self.assertEqual(len(tools), 4)

    def test_route_with_mcp_adds_typed_tool_metadata(self):
        router = _load("router", HERE / "router.py")
        client = _load("mcp_client", HERE / "mcp_client.py")
        tools = [{
            "name": "weather_lookup",
            "description": "Get the current weather forecast for a city",
        }]
        decision = router.route_with_mcp(
            "please get the current weather forecast for Seattle", tools)
        self.assertEqual(decision.meta["mcp_tool"], {
            "server": "local", "tool": "weather_lookup",
        })

    def test_route_with_mcp_keeps_local_route_without_safe_match(self):
        router = _load("router", HERE / "router.py")
        decision = router.route_with_mcp("fix the lint errors", [{
            "name": "weather_lookup",
            "description": "Get the current weather forecast for a city",
        }])
        self.assertNotIn("mcp_tool", decision.meta)

    def test_wa_discover_lists_tools(self):
        proc = subprocess.run(
            [PY, str(HERE / "wa.py"), "mcp", "discover",
             "--server", "local", "--config", str(self._config())],
            capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("route_decision", proc.stdout)

    def test_wa_call_records_result_without_arguments(self):
        ledger = self.root / "events.jsonl"
        env = dict(os.environ, AGENT_LEDGER=str(ledger))
        proc = subprocess.run(
            [PY, str(HERE / "wa.py"), "mcp", "call",
             "--server", "local", "--tool", "route_decision",
             "--args", '{"task_description":"secret-value"}',
             "--config", str(self._config())],
            capture_output=True, text=True, timeout=20, env=env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        events = [json.loads(line) for line in ledger.read_text().splitlines()]
        self.assertEqual(events[-1]["type"], "mcp_call")
        self.assertEqual(events[-1]["payload"]["server"], "local")
        self.assertEqual(events[-1]["payload"]["tool"], "route_decision")
        self.assertNotIn("secret-value", ledger.read_text())


if __name__ == "__main__":
    unittest.main()
