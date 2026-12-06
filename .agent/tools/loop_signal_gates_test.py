"""loop_signal_gates_test.py — 2026-12-05 audit-2 gates.

Pins the three behavioral fixes of the audit-2 pass:
1. cross-process ledger appends stay gapless (lockfile + no seq cache),
2. a run's script lifecycle produces a persisted loop_signal (the feature was
   a dangling chain: detect_script had no callers and nothing wrote the event),
3. the MCP client times out instead of hanging on a wedged server.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import _import

HERE = Path(__file__).resolve().parent
load = _import.load_module

ledger = load("ledger", HERE.parent / "core" / "ledger.py")
loop_detector = load("loop_detector", HERE / "loop_detector.py")
mcp_client = load("mcp_client", HERE / "mcp_client.py")

ROOT = HERE.resolve().parents[2]

_CHILD = (
    "import sys\n"
    "sys.path.insert(0, {core!r})\n"
    "import ledger\n"
    "from pathlib import Path\n"
    "for _ in range(5):\n"
    "    ledger.append_event({{'run_id': 'concurrent', 'type': 'probe'}}, Path(sys.argv[1]))\n"
)


class TestConcurrentLedgerWrites(unittest.TestCase):
    """Regression: a per-process seq cache went stale across processes."""

    def test_two_processes_appending_give_a_gapless_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "events.jsonl"
            script = _CHILD.format(core=str(HERE.parent / "core"))
            procs = [subprocess.Popen([sys.executable, "-c", script, str(target)])
                     for _ in range(2)]
            codes = [p.wait(timeout=60) for p in procs]
            self.assertEqual(codes, [0, 0])
            seqs = sorted(json.loads(line)["seq"] for line in
                          target.read_text(encoding="utf-8").splitlines()
                          if line.strip())
            self.assertEqual(seqs, list(range(1, 11)))

    def test_lockfile_is_released_after_each_append(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "events.jsonl"
            ledger.append_event({"run_id": "t", "type": "a"}, target)
            self.assertFalse(Path(str(target) + ".lock").exists())


class TestLoopSignalWiring(unittest.TestCase):
    """Regression: detect_script had no callers; loop_detect always null."""

    def test_persist_signal_journals_a_loop_signal(self):
        events = [
            {"type": "script_started", "payload": {}},
            {"type": "script_failed", "payload": {"reason": "boom"}},
            {"type": "script_failed", "payload": {"reason": "boom"}},
        ]
        appended: list[dict] = []

        def append(event):
            appended.append(event)
            return event

        stored = loop_detector.persist_signal("run-1", events, append)
        self.assertIsNotNone(stored)
        self.assertEqual(stored["type"], "loop_signal")
        self.assertEqual(stored["run_id"], "run-1")
        kinds = [s["signal"] for s in stored["payload"]["signals"]]
        self.assertIn("failure_persistence", kinds)

    def test_no_signal_when_the_run_is_clean(self):
        events = [{"type": "script_started", "payload": {"duration_s": 0.1}},
                  {"type": "script_completed", "payload": {"duration_s": 0.2}}]
        self.assertIsNone(loop_detector.persist_signal("run-2", events,
                                                        lambda e: e))

    def test_load_script_events_filters_by_run_and_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            path.write_text("\n".join([
                json.dumps({"run_id": "r1", "type": "script_started"}),
                json.dumps({"run_id": "r1", "type": "tool_call"}),
                json.dumps({"run_id": "r2", "type": "script_failed"}),
            ]) + "\n", encoding="utf-8")
            events = loop_detector.load_script_events("r1", path)
            self.assertEqual([e["type"] for e in events], ["script_started"])


class TestMcpClientTimeout(unittest.TestCase):
    """Regression: an initialized but silent server hung the client forever."""

    def test_request_times_out_instead_of_hanging(self):
        client = mcp_client.McpClient(
            [sys.executable, "-c", "import time; time.sleep(30)"],
            request_timeout_s=0.2)
        try:
            with self.assertRaises(RuntimeError) as ctx:
                client._request("initialize", {})
            self.assertIn("timed out", str(ctx.exception))
        finally:
            client.close()


if __name__ == "__main__":
    unittest.main()
