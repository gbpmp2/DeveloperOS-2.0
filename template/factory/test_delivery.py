import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest

from budget import Ledger
from harness_experiment import score
from skill_router import select
from release_verify import evaluate

ROOT = Path(__file__).parent
SHA = "a"*40


class Quality(unittest.TestCase):
    def test_targets(self):
        from quality_gate import MINIMUM, ZERO, assess
        passed = dict(MINIMUM, **dict.fromkeys(ZERO, 0), quality_preserved=True)
        self.assertEqual(assess(passed)["decision"], "manual-review")
        for field in passed:
            self.assertEqual(assess(dict(passed, **{field:None}))["decision"], "HOLD")
        self.assertEqual(assess(dict(passed,tenant_failures=1))["decision"], "HOLD")


class Routing(unittest.TestCase):
    def test_policy_inventory(self):
        from check import POLICY
        for name in POLICY.values():
            self.assertTrue((ROOT.parent / ".agents/skills" / name / "SKILL.md").exists(), name)

    def test_scope(self):
        order = json.loads((ROOT/"queue.example.json").read_text())["tasks"][0]["order"]
        order.update(scope=["src/api/payments.ts", "db/migrations/items.sql"], risks=["general"])
        result = select(order)
        self.assertIn("multi-tenant-data-isolation", result["skills"])
        self.assertIn("secure-endpoint-authorization", result["skills"])
        self.assertIn("release-and-recover", result["skills"])
        self.assertNotIn("saas-product-ux", result["skills"])
        self.assertIn("duplicate-payment-prevention", result["skills"])
        self.assertIn("test:A1", result["required"])
        for kind in ("bug", "landing", "product", "release"):
            self.assertTrue(select(dict(order, kind=kind))["skills"])
        with self.assertRaises(ValueError):
            select(dict(order, risks=["unknown"]))

    def test_identity(self):
        data = json.loads((ROOT/"harness.example.json").read_text())
        first = score(data, "routing", 20000000)[0]
        data["candidate"][0]["latency_ms"] += 10
        self.assertEqual(first["experiment"], score(data, "routing", 20000000)[0]["experiment"])
        self.assertNotEqual(first["experiment"], score(data, "context", 20000000)[0]["experiment"])


class Spending(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/"usage.db"
        self.rules = dict(task=[100,300], day=[110,320], week=[150,400],
                          rates={"m":[2,1,3]}, attempts=2, depth=2)
        self.book = Ledger(self.path, self.rules)

    def test_restart(self):
        self.book.reserve("A", "one", "m", 60, 30)
        book = Ledger(self.path, self.rules)
        self.assertRaises(ValueError, book.reserve, "A", "two", "m", 30, 1)
        self.assertEqual(book.pending(), ["one"])
        book.settle("one", 10, 30, 10)
        self.assertEqual(book.summary()["nanos"], 80)
        self.assertRaises(ValueError, book.settle, "one", 1, 0, 1)
        book.reserve("A", "two", "m", 10, 5)
        book.settle("two", 1, 0, 1)
        self.assertRaises(ValueError, book.reserve, "A", "three", "m", 1, 1)

    def test_week_and_cache(self):
        from datetime import datetime, timezone, timedelta
        from unittest.mock import patch
        start = datetime(2026, 12, 21, tzinfo=timezone.utc)
        with patch("budget.datetime") as clock:
            clock.now.return_value = start
            self.book.reserve("first", "one", "m", 80, 10)
            self.book.settle("one", 80, 0, 10)
            clock.now.return_value = start + timedelta(days=1)
            self.assertRaises(ValueError, self.book.reserve, "second", "two", "m", 70, 10)
            clock.now.return_value = start + timedelta(days=7)
            self.book.reserve("second", "two", "m", 70, 10)
            self.assertRaises(ValueError, self.book.reserve, "third", "two", "m", 1, 1)

    def test_atomic(self):
        def attempt(i):
            try:
                self.book.reserve(str(i), str(i), "m", 40, 20)
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(attempt, range(4))), 1)

    def test_excess(self):
        self.assertRaises(ValueError, self.book.reserve, "a", "x", "m", 1, 1, 3)
        self.book.reserve("a", "x", "m", 1, 1)
        self.assertRaises(ValueError, self.book.settle, "x", 1, 0, 8)
        self.assertEqual(self.book.summary()["nanos"], 26)
        self.assertRaises(ValueError, self.book.reserve, "b", "y", "m", 1, 1)


class Release(unittest.TestCase):
    def setUp(self):
        self.data = dict(sha=SHA, author="dev", trusted=["peer"], head=SHA, base="main",
                         reviews=[dict(login="peer", state="APPROVED", sha=SHA)],
                         unresolved=0, checks={"tests":"success", "security":"success"},
                         artifacts={"browser-evidence":True}, rollback="restore image",
                         owner="ops", window="15 min", stop_threshold="1%", baseline="0%")

    def test_release(self):
        def check(**patch):
            return evaluate(dict(self.data, **patch), SHA, ["tests","security"], ["browser-evidence"])["decision"]
        self.assertEqual(check(), "READY")
        for mutation in [dict(trusted=[]), dict(author="Peer"), dict(unresolved=1),
                         dict(head="b"*40), dict(checks={"tests":"success"}), dict(artifacts={}),
                         dict(rollback=""), dict(reviews=[]), dict(base="feature")]:
            self.assertEqual(check(**mutation), "HOLD")
        self.data["reviews"].append(dict(login="peer", state="CHANGES_REQUESTED", sha=SHA))
        self.assertEqual(check(), "HOLD")
