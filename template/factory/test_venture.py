import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch
import tempfile
import scorecard
from startup import read as read_profile
from queue_plan import plan
import toolkit


class VentureChecks(unittest.TestCase):
    def setUp(self):
        self.a, self.b = json.loads(Path(__file__).with_name("scorecard.example.json").read_text())

    def test_cost_includes_retries(self):
        self.assertEqual(scorecard.score(self.a)["cost_cents_per_accepted_feature"], 90)
        self.assertFalse(scorecard.compare(self.a, self.b)["hold"])

    def test_quality_over_savings(self):
        self.b.update(security_open=1, retained=1, clean_accepts=2)
        self.assertEqual(set(scorecard.compare(self.a, self.b)["hold"]),
                         {"security_open", "paid_retention", "without_rework"})

    def test_missing_denominator_and_invalid_data(self):
        self.b.update(paid=0, retained=0)
        self.assertIsNone(scorecard.score(self.b)["acquisition_cost_cents"])
        self.assertTrue(scorecard.compare(self.a, self.b)["hold"])
        for update in ({"activated": 21}, {"tokens": -2}, {"paid": True}, {"product":"other"}):
            with self.assertRaises(ValueError):
                scorecard.compare(self.a, dict(self.b, **update))

    def test_bad_binary_and_changed_cache_rejected(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(toolkit, "CACHE", Path(folder)), \
                patch.object(toolkit.platform, "system", return_value="Linux"), \
                patch.object(toolkit.platform, "machine", return_value="x86_64"):
            payload = Path(folder) / "payload"
            payload.write_bytes(b"invalid")
            with patch.object(toolkit.urllib.request, "urlopen", return_value=payload.open("rb")):
                with self.assertRaisesRegex(ValueError, "hash mismatch"):
                    toolkit.install("rtk")
            path = Path(folder) / toolkit.TOOLS["rtk"]["sha256"]
            path.mkdir()
            (path / "rtk").write_bytes(b"corruption")
            (path / "digest").write_text("wrong")
            with self.assertRaisesRegex(ValueError, "changed"):
                toolkit.install("rtk")

    def test_catalog_has_source_pins(self):
        self.assertEqual(len(toolkit.GUIDES), 61)
        for key in toolkit.GUIDES.values():
            self.assertIn(key, toolkit.SOURCES)
        for value in toolkit.SOURCES.values():
            self.assertRegex(value, "^[a-f0-9]{40}$")

    def test_dispatch(self):
        root = Path(__file__).resolve().parents[1]
        order = json.loads((root/".agents/skills/work-order-engine/example.json").read_text())
        route = json.loads((root/"factory/route.example.json").read_text())
        task = dict(order=order, state="approved", reviewer="other", routing=route)
        second = copy.deepcopy(task)
        second["order"].update(id="WO-43", owner="second", scope=["src"])
        queue = dict(tasks=[task, second], remaining=dict(tokens=5000, micros=90000))
        self.assertEqual(len(plan(queue, dict(read_profile(), mode='growth'))), 1)
        second["order"]["scope"] = ["test"]
        self.assertEqual(len(plan(queue, dict(read_profile(), mode='growth'))), 2)
        queue["remaining"]["tokens"] = 2000
        self.assertEqual(len(plan(queue, dict(read_profile(), mode='growth'))), 1)
        second["state"] = "claimed"
        second["order"]["scope"] = ["src"]
        self.assertEqual(plan(queue, dict(read_profile(), mode='growth')), [])
        task["order"]["scope"] = ["../escape"]
        with self.assertRaises(ValueError):
            plan(queue, dict(read_profile(), mode='growth'))

    def test_optional_adapters_are_pinned(self):
        for name, cmd in toolkit.adapters().items():
            self.assertRegex(" ".join(cmd), r"(?:==|@)(?:[0-9]+\.[0-9]+\.[0-9]+|[a-f0-9]{40})")
            with patch.object(toolkit.subprocess, "call", return_value=0) as invoke, \
                    patch.object(toolkit.sys, "argv", ["toolkit", "run", name, "--help"]):
                toolkit.main()
                invoke.assert_called_once_with([*cmd, "--help"])
