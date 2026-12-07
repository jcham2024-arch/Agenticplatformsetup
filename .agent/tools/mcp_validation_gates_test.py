"""mcp_validation_gates_test.py — JSON-RPC 2.0 + tool-input validation gates.

Split from feature_gates_test.py (hardening pass 2026-12-07) to keep each
file under the 200-line cap. Covers the request-shape rules both MCP servers
must enforce: jsonrpc version, id vs notification, params/arguments shape,
and the declared required tool fields.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestMcpRequestValidation(unittest.TestCase):
    """Malformed requests get the documented JSON-RPC error code."""

    def setUp(self):
        self.server = _load("mcp_server", HERE / "mcp_server.py")

    def test_invalid_request_shapes_are_rejected(self):
        # Non-object message, wrong/missing jsonrpc version, id null.
        for msg in (None, [], {"id": 1, "method": "ping"},
                    {"jsonrpc": "1.0", "id": 1, "method": "ping"},
                    {"jsonrpc": "2.0", "id": None, "method": "ping"}):
            resp = json.loads(self.server.handle(msg))
            self.assertEqual(resp["error"]["code"], -32600, msg)

    def test_a_notification_carries_no_id(self):
        self.assertIsNone(self.server.handle({"jsonrpc": "2.0", "method": "ping"}))

    def test_missing_required_argument_is_invalid_params(self):
        resp = json.loads(self.server.handle({
            "jsonrpc": "2.0", "id": 4, "method": "tools/call",
            "params": {"name": "route_decision", "arguments": {}}}))
        self.assertEqual(resp["error"]["code"], -32602)

    def test_non_object_params_and_arguments_are_invalid_params(self):
        bad_params = json.loads(self.server.handle({
            "jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": "nope"}))
        self.assertEqual(bad_params["error"]["code"], -32602)
        bad_args = json.loads(self.server.handle({
            "jsonrpc": "2.0", "id": 6, "method": "tools/call",
            "params": {"name": "route_decision", "arguments": "nope"}}))
        self.assertEqual(bad_args["error"]["code"], -32602)

    def test_every_tool_requires_its_declared_fields(self):
        cases = [
            ("route_decision", {"task_description": ""}),
            ("loop_detect", {"session_id": ""}),
            ("memory_query", {"tier": "working"}),
            ("memory_query", {"tier": "working", "query": 7}),
            ("ledger_read", {}),
        ]
        for name, arguments in cases:
            resp = json.loads(self.server.handle({
                "jsonrpc": "2.0", "id": 7, "method": "tools/call",
                "params": {"name": name, "arguments": arguments}}))
            self.assertEqual(resp["error"]["code"], -32602, (name, arguments))


if __name__ == "__main__":
    unittest.main()
