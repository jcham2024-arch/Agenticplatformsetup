"""feature_gates_2_test.py — NEXT-001 gates: PTC (P4) + hooks (P5).

Run: python3 -m unittest discover -s .agent/tools -p '*_gates_test.py'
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


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # required before exec: @dataclass resolves __module__
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


class TestPtc(unittest.TestCase):
    """Phase 4: batch script runs sandboxed; only the result surfaces."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.ptc = _load("agentic_tools", HERE / "agentic_tools.py")
        self.ledger = Path(self.root) / "events.jsonl"
        self.ptc._e.LEDGER = self.ledger
        os.environ["AGENT_LEDGER"] = str(self.ledger)  # inherited by the child
        (Path(self.root) / ".agent" / "config").mkdir(parents=True)
        for i in range(10):
            (Path(self.root) / f"f{i}.txt").write_text(f"body {i}\n")

    def tearDown(self):
        os.environ.pop("AGENT_LEDGER", None)
        self.tmp.cleanup()

    def test_batch_script_returns_filtered_result(self):
        root_json = json.dumps(self.root)
        source = (
            "import json\n"
            f"root = {root_json}\n"
            "out = []\n"
            "for i in range(10):\n"
            "    out.append(call('read_file', path=root + f'/f{i}.txt'))\n"
            "print(json.dumps({'total': len(out), 'first': out[0]}))\n"
        )
        result = self.ptc.run_script(source, "workspace-write", "run-ptc", self.root)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["result"]["total"], 10)
        # executor returns {ok, text} — the script's filter chose file 0 only
        self.assertIn("body 0", json.dumps(result["result"]["first"]))
        # only the script's result is returned; other raw bodies never surface
        self.assertNotIn("body 5", json.dumps(result["result"]))

    def test_timeout_emits_script_timeout(self):
        source = "import time\nprint(json.dumps({}))\n".replace(
            "print", "time.sleep(5) or print")
        result = self.ptc.run_script(source, "workspace-write", "run-ptc",
                                     self.root, timeout_s=1)
        self.assertEqual(result["error"], "ScriptTimeout")

    def test_preset_violation_denied_before_any_call(self):
        source = (
            "import json\n"
            "print(json.dumps(call('write_file', path='/etc/zz-agent-test', content='x')))\n"
        )
        result = self.ptc.run_script(source, "read-only", "run-ptc", self.root)
        self.assertTrue(result["ok"])  # script ran
        self.assertFalse(result["result"].get("ok"))  # tool call was denied
        self.assertTrue(result["result"].get("denied"))
        self.assertFalse(os.path.exists("/etc/zz-agent-test"))

    def test_network_import_blocked_offline(self):
        source = "import urllib.request\nprint(json.dumps({}))\n"
        result = self.ptc.run_script(source, "workspace-write", "run-ptc", self.root)
        self.assertEqual(result["error"], "ScriptRejected")

    def test_traditional_shape_stays_traditional(self):
        router = _load("router", HERE / "router.py")
        self.assertEqual(router.execution_mode("fix the bug in main.py"),
                         "TRADITIONAL")
        self.assertEqual(router.execution_mode("find all files with TODO and batch them"),
                         "PROGRAMMATIC")


class TestHooks(unittest.TestCase):
    """Phase 5: PreToolUse deny blocks and journals; failures never raise."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        mod = _load("hooks", AGENT / "core" / "hooks.py")
        self.executor = _load("executor", AGENT / "core" / "executor.py")
        self.executor.LEDGER = Path(self.tmp.name) / "events.jsonl"
        self.perms = _load("permissions", AGENT / "core" / "permissions.py")
        hook = Path(self.tmp.name) / "deny.py"
        hook.write_text(
            "import json,sys\n"
            "p=json.loads(sys.stdin.read())\n"
            "print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse',"
            " 'permissionDecision': 'deny', 'permissionDecisionReason': 'rm-rf blocked'}}))\n")
        hook.chmod(0o755)  # command hooks execute directly (shebang python3)
        self.registry = mod.HookRegistry(config_path=self.tmp.name)  # no config file
        self.registry.hooks = [{"event": "PreToolUse", "matcher": "run_command",
                                "type": "command", "command": str(hook), "timeout": 5}]

    def tearDown(self):
        self.tmp.cleanup()

    def test_deny_blocks(self):
        out = self.registry.fire("PreToolUse", {"tool": "run_command",
                                                "args": {"cmd": "rm"},
                                                "run_id": "run-h"})
        self.assertEqual(out["decision"], "deny")

    def test_no_hooks_allows(self):
        self.registry.hooks = []
        out = self.registry.fire("PreToolUse", {"tool": "read_file"})
        self.assertEqual(out["decision"], "allow")

    def test_broken_hook_is_non_blocking(self):
        self.registry.hooks = [{"event": "PreToolUse", "matcher": "*",
                                "type": "command", "command": "exit 1", "timeout": 5}]
        out = self.registry.fire("PreToolUse", {"tool": "read_file"})
        self.assertEqual(out["decision"], "allow")
        # A broken hook must not block the agent, but it must not be silent.
        self.assertTrue(out["failures"])

    def test_executor_honors_a_denying_hook(self):
        self.executor._hb._h.HookRegistry = lambda *a, **k: self.registry
        call = self.perms.ToolCall(tool="run_command",
                                   args={"cmd": "rm", "args": ["-rf", "/"]})
        out = self.executor.execute(call, self.perms.PermissionPreset.FULL_ACCESS,
                                    "run-h", self.tmp.name)
        self.assertFalse(out["ok"])
        self.assertTrue(out["denied"])
        self.assertIn("rm-rf blocked", out["reason"])
        ledger = Path(self.tmp.name, "events.jsonl").read_text()
        self.assertIn("hook_denied", ledger)

    def test_executor_allows_when_the_hook_allows(self):
        self.registry.hooks = []
        self.executor._hb._h.HookRegistry = lambda *a, **k: self.registry
        Path(self.tmp.name, "f.txt").write_text("x", encoding="utf-8")
        call = self.perms.ToolCall(tool="read_file", args={"path": "f.txt"})
        out = self.executor.execute(call, self.perms.PermissionPreset.READ_ONLY,
                                    "run-h", self.tmp.name)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["text"], "x")


if __name__ == "__main__":
    unittest.main()
