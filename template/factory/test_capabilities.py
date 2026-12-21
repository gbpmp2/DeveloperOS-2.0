import copy
import json
from pathlib import Path
import unittest

from capabilities import ROOT, ROUTES, resolve
from evidence import benchmark, portfolio
from startup import read as read_profile
from queue_plan import check, plan


def fixture(name):
    return json.loads((ROOT / "factory" / (name + ".example.json")).read_text())


class CoverageTests(unittest.TestCase):
    def test_routes_match_documented_risks(self):
        rows = (ROOT / "docs/capabilities.md").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(ROUTES), 12)
        for name in ROUTES:
            with self.subTest(name=name):
                path = resolve(name)["workflow"]
                row, = [line for line in rows if line.startswith("| " + name + " |")]
                self.assertIn(path, row)
                order = fixture("queue")["tasks"][0]["order"]
                order["risks"] = [row.split("|")[3].strip()]
                self.assertIn(Path(path).parent.name, check(order, "ready", None))

    def test_shared_capacity_counts_claims_and_normalizes_owner(self):
        queue = fixture("queue")
        first = queue["tasks"][0]
        first["state"] = "claimed"
        for number in (2, 3):
            task = copy.deepcopy(first)
            task["order"].update(id=str(number), owner=str(number), scope=[f"src/{number}"])
            task["state"] = "approved"
            queue["tasks"].append(task)
        self.assertEqual([entry["id"] for entry in plan(queue, dict(read_profile(), mode='growth'))], ["2"])
        queue["tasks"][1]["order"]["owner"] = " TEAM-A "
        self.assertEqual([entry["id"] for entry in plan(queue, dict(read_profile(), mode='growth'))], ["3"])
        queue["tasks"][1]["state"] = "claimed"
        self.assertEqual(plan(queue, dict(read_profile(), mode='growth')), [])

    def test_matched_trials(self):
        rows = fixture("benchmark")
        self.assertFalse(benchmark(rows)["hold"])
        rows["candidate"][0]["fixture"] = "other"
        with self.assertRaises(ValueError):
            benchmark(rows)

    def test_cheaper_but_regressed(self):
        for update in (dict(accepted=False), dict(regressions=1), dict(tokens=99000), dict(cost_micros=99000)):
            rows = fixture("benchmark")
            rows["candidate"][0].update(update)
            self.assertTrue(benchmark(rows)["hold"])

    def test_retry_cost_is_retained(self):
        rows = fixture("benchmark")
        for variant in rows.values():
            variant.append(dict(variant[0], task="failed", accepted=False))
        self.assertEqual(benchmark(rows)["candidate"]["tokens_per_accepted"], 12200)

    def test_budget_and_fit(self):
        data = fixture("portfolio")
        self.assertEqual(portfolio(data)["next"], "manual review")
        for update in (dict(window_complete=False), dict(paid=0, retained=0),
                       dict(retained=1), dict(spent_cents=50000), dict(security_open=1)):
            trial = copy.deepcopy(data)
            trial["ventures"][0].update(update)
            result = portfolio(trial)
            self.assertEqual(result["next"], "hold")
            self.assertFalse(result["ventures"][1]["hold"])
        data["budget_cents"] = 1
        self.assertTrue(portfolio(data)["budget_exceeded"])

    def test_invalid_or_missing_evidence(self):
        data = fixture("portfolio")
        for update in (dict(owner=" "), dict(evidence=""), dict(retained=11),
                       dict(spent_cents=True), dict(product=" DEMO ENTERPRISE ")):
            trial = copy.deepcopy(data)
            trial["ventures"][0].update(update)
            with self.assertRaises(ValueError):
                portfolio(trial)


if __name__ == "__main__":
    unittest.main()
