from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from startup import dashboard, compare, ROOT
from queue_plan import plan
from skill_router import select, check
from install_local import command


def read(name):
    return json.loads((ROOT/"factory"/name).read_text())


class Startup(unittest.TestCase):
    def setUp(self):
        self.data = dict(mode="startup",growth=dict(customers=100,paid=10),
                         customers=0,paid=0,interviews=0,started=None,first_sale=None,
                         currency="USD",features=[])
        self.queue = read("queue.example.json")
        first = self.queue["tasks"][0]
        self.order = first["order"]
        other = deepcopy(first)
        other["order"].update(id="extra", owner="second", scope=["extra.py"])
        self.queue["tasks"].append(other)

    def test_modes(self):
        self.assertEqual(len(plan(self.queue, dict(self.data,mode="startup"))), 1)
        auto = dict(self.data, mode="auto", customers=100, paid=9,
                    started="2026-01-01", first_sale="2026-01-05")
        self.assertEqual(len(plan(self.queue, auto)), 1)
        auto["paid"] = 10
        self.assertEqual(len(plan(self.queue, auto)), 2)
        self.queue["tasks"][0]["state"] = "claimed"
        self.assertEqual(plan(self.queue, self.data), [])
        self.queue["tasks"][0]["state"] = "approved"
        self.assertEqual(dashboard(auto)["days_to_first_sale"], 4)
        self.assertEqual(len(plan(self.queue, dict(auto, mode="startup"))), 1)
        with self.assertRaises(ValueError):
            dashboard(dict(auto, paid=101))

    def test_routing(self):
        library = list((ROOT/".agents/skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(library),60)
        for path in library:
            name = path.parent.name
            self.assertIn(name,select(dict(self.order,extra_skills=[name]))["skills"])
        small = dict(self.order, scope=["docs/help.md"], risks=["general"])
        self.assertEqual(select(small)["skills"], ["review-and-integrate"])
        big = select(small, ["api/payments.py","ui/index.html"], mode="startup")
        for gate in ["test:replay","test:financial-boundary","test:authorization",
                     "test:tenant-denial","test:browser"]:
            self.assertIn(gate,big["required"])
        self.assertIn("duplicate-payment-prevention", big["skills"])
        self.assertLessEqual(len(big["read_first"]), 3)
        self.assertIn("duplicate-payment-prevention",big["read_first"])
        billing = select(small, ["src/refunds.py"])
        self.assertTrue({"test:authorization","test:tenant-denial","test:replay"} <= set(billing["required"]))
        self.assertEqual(set(big["read_first"]+big["on_demand"]),set(big["skills"]))
        self.assertIn("redis-token-bucket-rate-limiter",select(dict(
            small, extra_skills=["redis-token-bucket-rate-limiter"]))["skills"])
        with self.assertRaises(ValueError):
            select(dict(small, extra_skills=["../docs"]))
        with self.assertRaises(ValueError):
            check(dict(small, risks=["billing"], evidence={}), "verify", "a"*40)

    def test_install(self):
        with tempfile.TemporaryDirectory() as td:
            parent = Path(td).resolve()
            root = parent/"app"
            root.mkdir()
            (parent/"package.json").write_text("{}")
            with self.assertRaises(ValueError):
                command(root,root)
            (root/"package.json").write_text('{"private":true}')
            (root/"package-lock.json").write_text("{}")
            with self.assertRaises(ValueError):
                command(root,parent)
            args = command(root,root)
            self.assertIn(str(root),args)
            self.assertIn("--ignore-scripts",args)

    def test_required_proof(self):
        order = dict(self.order, risks=["billing"], scope=["refunds.py"])
        sha = "b"*40
        proof = {k:dict(sha=sha,status="pass",link="synthetic-run")
                 for k in check(order,"ready",None)}
        check(dict(order,evidence=proof),"verify",sha)
        for name in ("authorization","tenant-denial","financial-boundary","replay"):
            reduced = dict(proof)
            del reduced["test:"+name]
            with self.assertRaises(ValueError):
                check(dict(order,evidence=reduced),"verify",sha)

    def test_dashboard(self):
        item = dict(id="a", accepted=True,tokens=10,micros=25)
        data = dict(self.data,features=[item,dict(item,id="b",accepted=False)])
        self.assertEqual(dashboard(data)["tokens_per_accept"],20)
        self.assertEqual(dashboard(data)["micros_per_accept"],50)
        data["features"][1]["micros"]=None
        self.assertIsNone(dashboard(data)["micros_per_accept"])
        with self.assertRaises(ValueError):
            dashboard(dict(data,features=[item,item]))

    def test_ablation(self):
        base = dict(task="t",model="m",seed=1,accepted=True,checks=True,
                    tokens=50,micros=20,skill="debug-and-regression",currency="USD")
        rows = [dict(base,arm=a) for a in ("off","brief","full")]
        rows[1]["tokens"] = 30
        self.assertEqual(compare(rows)["brief"]["tokens_per_accept"],30)
        for bad in [rows[:-1], rows+[rows[0]], rows[:2]+[dict(rows[2],model="x")]]:
            with self.assertRaises(ValueError):
                compare(bad)
        rows[2]["checks"] = False
        self.assertEqual(compare(rows)["full"]["accepted"],0)


if __name__ == "__main__":
    unittest.main()
