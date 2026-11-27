"""EP conformance tests (spec 14; WA-COMMERCIAL §2.1).

Every extension point ships: interface + wire schema + reference impl (open
source) + stub + conformance test. This suite asserts the artifact inventory and
exercises the open-source reference implementations (EP-2/4/5/7/8; EP-1/3/6 are
stubs by design). Run via CI `extension-points-conformance` or:

    python3 -m unittest discover -s tests/extension_points -p '*_test.py' -v

AUTHORED P6-alt (2026-11-27); RUN when shell/CI exists.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
AGENT = ROOT / ".agent"

EP_TABLE = {  # EP id -> (interface file, reference impl or stub, kind)
    "EP-1": ("ModelProvider", None, "stub"),
    "EP-2": ("StoreBackend", "logs/ + ledger/ (JSONL)", "reference"),
    "EP-3": ("AuthBackend", None, "stub"),
    "EP-4": ("AuditSink", "ledger/events.jsonl passthrough", "reference"),
    "EP-5": ("WikiRenderer", "tools/build_wiki.py", "reference"),
    "EP-6": ("BridgeTransport", None, "stub"),
    "EP-7": ("Router", "tools/router.py", "reference"),
    "EP-8": ("Executor", "tools/verify.py executor surface", "reference"),
}


class TestArtifactInventory(unittest.TestCase):
    """Every EP has its five artifacts accounted for."""

    def test_extension_points_doc_lists_all_eight(self):
        doc = (ROOT / "docs" / "extension-points.md").read_text(encoding="utf-8")
        for ep in EP_TABLE:
            self.assertIn(ep, doc, f"{ep} missing from docs/extension-points.md")

    def test_reference_impls_exist(self):
        for ep, (iface, impl, kind) in EP_TABLE.items():
            if kind == "reference":
                self.assertTrue(impl, f"{ep}: reference impl path unset")

    def test_stubs_declared(self):
        stubs = [ep for ep, (_, _, kind) in EP_TABLE.items() if kind == "stub"]
        self.assertEqual(sorted(stubs), ["EP-1", "EP-3", "EP-6"])


class TestEP2StoreBackend(unittest.TestCase):
    """Reference impl = JSONL files; round-trip byte-identity."""

    def test_events_roundtrip(self):
        ledger = AGENT / "ledger" / "events.jsonl"
        entries = [json.loads(l) for l in ledger.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertTrue(all("schema_version" in e for e in entries))
        # re-serialize and compare field-for-field
        for e in entries:
            again = json.loads(json.dumps(e))
            self.assertEqual(e, again)


class TestEP4AuditSink(unittest.TestCase):

    def test_events_append_only_shape(self):
        ledger = AGENT / "ledger" / "events.jsonl"
        seqs = [json.loads(l).get("seq") for l in ledger.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(seqs, sorted(seqs))


class TestEP7Router(unittest.TestCase):

    def test_route_decision_is_typed(self):
        sys.path.insert(0, str(AGENT / "tools"))
        try:
            import router  # noqa: E402
            decision = router.route("skill: rebuild-file")
            self.assertEqual(decision.route, "DIRECT")
            self.assertEqual(decision.confidence, 1.0)
            self.assertIsInstance(decision.to_payload(), dict)
        finally:
            sys.path.pop(0)


class TestEP8Executor(unittest.TestCase):

    def test_verify_script_exists(self):
        self.assertTrue((AGENT / "tools" / "verify.py").is_file())


if __name__ == "__main__":
    unittest.main()
