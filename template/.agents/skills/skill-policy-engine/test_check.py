import json
import unittest
from pathlib import Path

from check import check, unique

ROOT = Path(__file__).resolve().parents[1]
SHA = "a" * 40


class FactoryTest(unittest.TestCase):
    def test_scope_rejected_before_scheduling(self):
        for path in ("../escape", "src.", "src /file", "src/*", "/root"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                check(dict(self.order, scope=[path]), "ready", None)

    def setUp(self):
        self.order = json.loads((ROOT / "work-order-engine/example.json").read_text())
        self.keys = check(self.order, "ready", None)
        self.order["evidence"] = {
            k: {"sha": SHA, "status": "pass", "link": "https://example.invalid/test"}
            for k in self.keys
        }

    def test_verified(self):
        self.assertEqual(set(check(self.order, "verify", SHA)), {
            "test:A1", "test:A2", "test:authorization", "test:tenant-denial", "review-and-integrate",
            "secure-endpoint-authorization", "multi-tenant-data-isolation"
        })

    def test_rejected(self):
        for field, value in [("dependencies", {"WO-41": "blocked"}),
                             ("checks", {"A1": "test"}), ("risks", ["unknown"]),
                             ("risks", ["api", "tenant", "billing"]), ("evidence", {})]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                check({**self.order, field: value}, "verify", SHA)

    def test_stale_or_failed(self):
        with self.assertRaises(ValueError):
            check(self.order, "verify", "b" * 40)
        self.order["evidence"]["test:A2"]["status"] = "failed"
        with self.assertRaises(ValueError):
            check(self.order, "verify", SHA)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            json.loads('{"A1":1,"A1":2}', object_pairs_hook=unique)


if __name__ == "__main__":
    unittest.main()
