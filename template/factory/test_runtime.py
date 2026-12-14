import json
import unittest
from pathlib import Path
from route import route


class Routing(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(Path(__file__).with_name("route.example.json").read_text())

    def test_cheapest_eligible(self):
        base = self.plan["models"][0]
        self.plan["models"].extend([dict(base, id="cheap", micros=1),
                                    dict(base, id="denied", approved=False, micros=0)])
        self.assertEqual(route(self.plan), "cheap")

    def test_reserved_capacity(self):
        self.plan["spent"]["tokens"] = 4500
        self.plan["models"][0]["tokens"] = 0
        with self.assertRaises(ValueError):
            route(self.plan)

    def test_switch_preserves_budget(self):
        first = self.plan["models"][0]
        self.plan["models"].append(dict(first, id="backup", micros=50000))
        self.plan["unavailable"] = [first["id"]]
        self.assertEqual(route(self.plan), "backup")
        self.plan["spent"]["micros"] += 20000
        with self.assertRaises(ValueError):
            route(self.plan)

    def test_block(self):
        for field, value in [("micros", 60001), ("tokens", 3501), ("approved", False),
                             ("evaluated", False), ("policy", "private"), ("task", "other"),
                             ("tokens", -1), ("micros", None)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                route(dict(self.plan, models=[dict(self.plan["models"][0], **{field: value})]))


if __name__ == "__main__":
    unittest.main()
