import json
from pathlib import Path
import unittest

from harness_cost import compare, unique


class HarnessCost(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("harness.example.json").read_text())
        self.row = self.data["candidate"][0]
        self.req = self.row["requests"][0]

    def test_task_cost_includes_review(self):
        result = compare(self.data)
        self.assertEqual(result["hold"], [])
        self.assertEqual(result["baseline"]["cost_nanos"], 6000000)
        self.assertEqual(result["candidate"]["agent_nanos"]["reviewer"], 1100000)
        self.assertEqual(result["candidate"]["source_nanos"]["diff"]["uncached"], 800000)

    def test_more_cached_tokens_can_cost_less(self):
        self.req["usage"]["diff"]["cached"] = 2500
        self.assertFalse(compare(self.data)["hold"])

    def test_fewer_tokens_can_cost_more(self):
        self.req["usage"]["diff"]["output"] = 600
        self.assertIn("no cost improvement", compare(self.data)["hold"])

    def test_work_lost(self):
        self.row.update(accepted=False, regressions=1, latency_ms=1300)
        self.req["tools"][0]["ok"] = False
        hold = compare(self.data)["hold"]
        self.assertIn("quality regression", hold)
        self.assertIn("latency_ms_per_task", hold)
        self.assertIn("tool errors: git", hold)

    def test_retry_charged(self):
        self.row["requests"].append(dict(self.req, id="retry"))
        result = compare(self.data)
        self.assertEqual(result["candidate"]["cost_nanos"], 4500000)
        self.assertIn("requests_per_task", result["hold"])
        self.assertEqual(result["candidate"]["tools"]["git"]["task_share"], 1)

    def test_bad_data(self):
        for key, value in (("static_input", True), ("model", "absent"), ("id", "candidate1"),
                           ("usage", {"partial": {"cached": 1}})):
            with self.subTest(key=key), self.assertRaises((ValueError, KeyError)):
                self.row["requests"][0] = dict(self.req, **{key: value})
                compare(self.data)
        with self.assertRaises(ValueError):
            unique([("cached", 1), ("cached", 2)])
