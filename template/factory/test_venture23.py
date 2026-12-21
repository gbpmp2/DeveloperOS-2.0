import json
from pathlib import Path
import unittest

from venture23 import audit, compile_orders


class VentureReview(unittest.TestCase):
    def setUp(self):
        def fixture(name):
            return json.loads(Path(__file__).with_name("venture23."+name+".json").read_text())
        self.plan = fixture("plan")
        self.obs = fixture("observed")

    def test_compile(self):
        row, = compile_orders(self.plan)
        self.assertEqual(row["order"]["feedback"], "FB-9")
        self.assertIn("secure-endpoint-authorization", row["routing"]["skills"])
        self.assertIn("multi-tenant-data-isolation", row["routing"]["skills"])
        self.assertEqual(set(row["order"]["criteria"]), {"A1","A2"})

    def test_invalid_inputs(self):
        for patch in [dict(actor=""), dict(target=120), dict(slices=[]),
                      dict(slices=self.plan["slices"]*2)]:
            with self.assertRaises(ValueError):
                compile_orders(dict(self.plan, **patch))
        for patch in [dict(results={}), dict(requirement="old"), dict(costs_cents={}),
                      dict(customers=0), dict(errors=-1), dict(stage=7), dict(context_chars=True)]:
            with self.assertRaises(ValueError):
                audit(self.plan, dict(self.obs, **patch))

    def test_counterexample(self):
        self.obs["results"]["WO-42"]["A2"]["actual"] = "allowed"
        result = audit(self.plan, self.obs)
        self.assertEqual(result["failures"][0]["reproduce"], "journey.denied")
        self.assertEqual(result["blocked"], ["golden"])
        self.assertIsNone(result["next_percent"])

    def test_holds(self):
        for field,value,reason in [
            ("edges",["ui->db"],"edges"), ("permissions",["deploy"],"permissions"),
            ("tokens",["rogue"],"tokens"), ("response",{"status":True,"id":"x"},"contract"),
            ("p95_ms",351,"telemetry"), ("requests",50,"telemetry"), ("errors",6,"telemetry"),
            ("context_chars",4001,"context"), ("viewports",[390],"design"),
            ("serious_a11y",1,"design"), ("variant",[10,100],"growth"),
            ("control",[1,5],"control"), ("outcome",90,"customer"), ("revenue_cents",0,"margin")]:
            with self.subTest(field=field):
                report = audit(self.plan, dict(self.obs, **{field:value}))
                self.assertIn(reason, report["blocked"])
                self.assertEqual(report["decision"], "hold")
                self.assertIsNone(report["next_percent"])

    def test_review(self):
        result = audit(self.plan, self.obs)
        self.assertEqual(result["decision"], "manual-review")
        self.assertEqual(result["priority"], ["WO-42"])
        self.assertEqual(result["next_percent"], 10)
        self.assertEqual(result["margin_percent"], 85)
        self.assertEqual(result["cost_per_customer_cents"], 750)
        self.assertEqual(result["lift_points"], 13)
        self.assertIsNone(audit(self.plan, dict(self.obs, stage=100))["next_percent"])
