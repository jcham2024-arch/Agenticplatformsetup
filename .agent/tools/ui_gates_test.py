"""feature_gates_3_test.py — NEXT-001 gates: replay (P6) + web (P7).

Run: python3 -m unittest discover -s .agent/tools -p '*_gates_test.py'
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


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # required before exec: @dataclass resolves __module__
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


class TestReplay(unittest.TestCase):
    """Phase 6: replay renders in seq order; --json is valid JSONL."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.replay = _load("replay", HERE / "replay.py")
        self.replay.LEDGER = Path(self.tmp.name) / "events.jsonl"
        self.replay.LEDGER.write_text(
            json.dumps({"schema_version": 1, "id": "a", "run_id": "r1", "seq": 1,
                        "ts": "2026-11-30T00:00:00Z", "type": "user_input",
                        "payload": {"q": "hello"}}) + "\n" +
            json.dumps({"schema_version": 1, "id": "b", "run_id": "r1", "seq": 2,
                        "ts": "2026-11-30T00:00:01Z", "type": "tool_call",
                        "payload": {"tool": "read_file", "args": {"path": "x"}}}) + "\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_render_in_seq_order(self):
        events = self.replay.run_id_events(self.replay.load_events(), "r1")
        lines = [self.replay.render_event(e) for e in events]
        self.assertEqual(len(lines), 2)
        self.assertIn("user_input", lines[0])
        self.assertLess(lines[0].split()[0].strip(), lines[1].split()[0].strip())

    def test_missing_run_renders_nothing(self):
        self.assertEqual(self.replay.run_id_events(self.replay.load_events(), "zz"), [])


class TestWeb(unittest.TestCase):
    """Phase 7: page renderers work without a socket."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.web = _load("web", HERE / "web.py")
        self.web.LEDGER = Path(self.tmp.name) / "events.jsonl"
        self.web.LEDGER.write_text(
            json.dumps({"schema_version": 1, "id": "a", "run_id": "r1", "seq": 1,
                        "ts": "2026-11-30T00:00:00Z", "type": "user_input",
                        "payload": {"q": "hello"}}) + "\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_sessions_grouped(self):
        rows = self.web.sessions(self.web.load_events())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["run_id"], "r1")
        self.assertIn("r1", self.web.page_index())

    def test_page_session_renders_events(self):
        page = self.web.page_session("r1")
        self.assertIn("user_input", page)
        self.assertIn("/session/r1/raw", page)


if __name__ == "__main__":
    unittest.main()
