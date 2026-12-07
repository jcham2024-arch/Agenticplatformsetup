"""hardening_gates_test.py — 2026-12-05 hardening pass gates.

Covers the fixes from the ponytail audit: ledger lockfile fallback, protected
workspace paths, bounded memory queries, multi-hunk diff replay, corruption
stop on a malformed diff log, the PTC dynamic-import gate, and the MCP
server's -32603 path. Each test states the regression it pins.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

import _import

HERE = Path(__file__).resolve().parent
load = _import.load_module

ledger = load("ledger", HERE.parent / "core" / "ledger.py")
permissions = load("permissions", HERE.parent / "core" / "permissions.py")
rebuild = load("rebuild", HERE / "rebuild.py")
memory = load("memory", HERE / "memory.py")
mcp_server = load("mcp_server", HERE / "mcp_server.py")
agentic_tools = load("agentic_tools", HERE / "agentic_tools.py")

Preset = permissions.PermissionPreset
ROOT = HERE.resolve().parents[2]
WORKSPACE_WRITE = Preset.WORKSPACE_WRITE


class TestLedgerLock(unittest.TestCase):
    """Regression: concurrent append on a flock-less FS duplicated seqs."""

    def test_appends_are_seq_gapless_and_release_the_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            first = ledger.append_event({"run_id": "t", "type": "a"}, path)
            second = ledger.append_event({"run_id": "t", "type": "b"}, path)
            self.assertEqual([first["seq"], second["seq"]], [1, 2])
            self.assertFalse((Path(tmp) / "events.jsonl.lock").exists())
    def test_line_without_numeric_seq_does_not_reset_the_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            ledger.append_event({"run_id": "t", "type": "a"}, path)
            with path.open("a", encoding="utf-8") as handle:
                handle.write('{"type":"no-seq"}\n')
            ledger.append_event({"run_id": "t", "type": "b"}, path)
            lines = [json.loads(line) for line in
                     path.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(lines[-1]["seq"], 2)

    def test_unterminated_final_line_refuses_the_append(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            ledger.append_event({"run_id": "t", "type": "a"}, path)
            with path.open("a", encoding="utf-8") as handle:
                handle.write('{"partial":')
            with self.assertRaises(RuntimeError):
                ledger.append_event({"run_id": "t", "type": "b"}, path)

    def test_a_live_lock_is_not_broken_but_a_dead_owner_is(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            lock = Path(tmp) / "events.jsonl.lock"
            lock.write_text("999999 deadbeef", encoding="utf-8")
            ledger.append_event({"run_id": "t", "type": "a"}, path)
            self.assertFalse(lock.exists())
            lock.write_text(f"{os.getpid()} liveowner", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                ledger.append_event({"run_id": "t", "type": "b"}, path)


class TestProtectedPaths(unittest.TestCase):
    """Regression: workspace-write could overwrite the append-only stores."""

    def test_ledger_write_denied_normal_write_allowed(self):
        write = permissions.ToolCall("write_file", {"path": ".agent/ledger/events.jsonl"})
        doc = permissions.ToolCall("write_file", {"path": "docs/notes.md"})
        root = str(ROOT)
        self.assertEqual(permissions.check_permission(write, WORKSPACE_WRITE, root),
                         permissions.PermissionDecision.DENY)
        self.assertEqual(permissions.check_permission(doc, WORKSPACE_WRITE, root),
                         permissions.PermissionDecision.ALLOW)

    def test_config_and_state_are_protected_too(self):
        root = str(ROOT)
        for target in (".agent/config/hooks.json", ".agent/state/x.json", ".git/config"):
            call = permissions.ToolCall("write_file", {"path": target})
            self.assertEqual(permissions.check_permission(call, WORKSPACE_WRITE, root),
                             permissions.PermissionDecision.DENY, target)


class TestRebuildDiffReplay(unittest.TestCase):
    """Regression: only the first -/+ pair of an entry was applied."""

    def _rebuild(self, tmp: str, lines: list[str]) -> str | None:
        original = rebuild.DIFF_LOG
        rebuild.DIFF_LOG = Path(tmp) / "diff-log.jsonl"
        try:
            rebuild.DIFF_LOG.write_text("".join(json.dumps(e) + "\n" for e in lines),
                                        encoding="utf-8")
            return rebuild._rebuild_file("docs/x.md")
        finally:
            rebuild.DIFF_LOG = original

    def test_two_hunk_modify_reconstructs_both_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            content = self._rebuild(tmp, [
                {"path": "docs/x.md", "op": "add", "seq": 1, "diff": "alpha\nbeta\ngamma\n"},
                {"path": "docs/x.md", "op": "modify", "seq": 2,
                 "diff": "-alpha\n+ALPHA\n-beta\n+BETA\n"},
            ])
            self.assertEqual(content, "ALPHA\nBETA\ngamma\n")

    def test_malformed_diff_log_line_stops_as_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = rebuild.DIFF_LOG
            rebuild.DIFF_LOG = Path(tmp) / "diff-log.jsonl"
            rebuild.DIFF_LOG.write_text("{not json}\n", encoding="utf-8")
            try:
                with self.assertRaises(SystemExit):
                    rebuild._rebuild_file("docs/x.md")
            finally:
                rebuild.DIFF_LOG = original


class TestMemoryCaps(unittest.TestCase):
    """Regression: an empty query returned a whole tier with full contents."""

    def _tier(self, tmp: str, files: int, pad: str = "x") -> Path:
        root = Path(tmp) / "memory"
        (root / "working").mkdir(parents=True)
        for i in range(files):
            (root / "working" / f"f{i:02}.md").write_text(pad, encoding="utf-8")
        return root

    def test_query_is_capped_at_max_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = memory.MEMORY_ROOT
            memory.MEMORY_ROOT = self._tier(tmp, memory.MAX_ENTRIES + 5)
            try:
                self.assertEqual(len(memory.query("working", "")), memory.MAX_ENTRIES)
            finally:
                memory.MEMORY_ROOT = original

    def test_oversize_entry_is_truncated_with_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            original = memory.MEMORY_ROOT
            memory.MEMORY_ROOT = self._tier(tmp, 1, pad="y" * (memory.MAX_ENTRY_CHARS + 1))
            try:
                content = memory.query("working", "")[0]["content"]
                self.assertTrue(content.endswith("[truncated]"))
                self.assertLessEqual(
                    len(content),
                    memory.MAX_ENTRY_CHARS + len("\u2026[truncated]"))
            finally:
                memory.MEMORY_ROOT = original


class TestPtcGate(unittest.TestCase):
    """Regression: __import__/eval bypassed the offline import gate."""

    def test_dynamic_import_and_eval_calls_are_blocked(self):
        preset = WORKSPACE_WRITE
        blocked = [
            'print(__import__("socket"))',
            'print(eval("1+1"))',
            "import importlib\nimportlib.import_module('socket')",
        ]
        for source in blocked:
            reason = agentic_tools._validate_script(source, preset)
            self.assertIsNotNone(reason, source)

    def test_plain_script_still_passes(self):
        self.assertIsNone(agentic_tools._validate_script("print(1)", WORKSPACE_WRITE))


class TestMcpServerFaults(unittest.TestCase):
    """Regression: an unexpected tool fault killed the stdio session."""

    def test_unexpected_tool_error_maps_to_32603(self):
        original = mcp_server.tool_memory_query
        mcp_server.tool_memory_query = lambda *a, **k: (_ for _ in ()).throw(OSError("disk gone"))
        try:
            resp = json.loads(mcp_server.handle({
                "jsonrpc": "2.0", "id": 1, "method": "tools/call",
                "params": {"name": "memory_query",
                           "arguments": {"tier": "working", "query": ""}},
            }))
        finally:
            mcp_server.tool_memory_query = original
        self.assertEqual(resp["error"]["code"], -32603)


if __name__ == "__main__":
    unittest.main()
