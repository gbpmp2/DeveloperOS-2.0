from contextlib import closing
import unittest

from grade_orders import TASKS, database, decode, evaluate


class Reports(unittest.TestCase):
    def test_reference_queries(self):
        # Independent hand-calculated results for the mixed workspace.
        expected = [40700,51999,11299,4,4,22000,3,1,3,63298,
                    4,3,2,2,2,101,2,2,1,3,
                    623,82,3,3,2,290,1,250,1,53]
        self.assertEqual(len(TASKS), 30)
        with closing(database()) as db:
            for item, result in zip(TASKS, expected):
                with self.subTest(task=item["id"]):
                    self.assertEqual(db.execute(item["sql"],("alpha",)).fetchone(),(result,))
                    self.assertEqual(evaluate(db,item,item["sql"]), "pass")
                    self.assertEqual(db.execute(item["sql"],("empty",)).fetchone(),(0,))

    def test_meter_resume(self):
        import json
        from pathlib import Path
        import tempfile
        from unittest.mock import patch
        from run_orders import collect, DIGEST, meter
        from grade_orders import measure
        calls = []
        def request(path, body=None):
            if path == "tags":
                return {"models":[dict(name=meter.MODEL, digest=DIGEST)]}
            calls.append(body)
            start = (len(calls)-1)//2 * 5
            return dict(prompt_eval_count=20, eval_count=100, total_duration=1000,load_duration=0,
                        response=json.dumps([t["sql"] for t in TASKS[start:start+5]]))
        with tempfile.TemporaryDirectory() as directory, patch.object(meter, "request", request):
            with patch("builtins.print"):
                collect(Path(directory))
                collect(Path(directory))
            self.assertEqual(len(calls),12)
            for result in measure(Path(directory)).values():
                self.assertEqual(result["accepted"],30)
                self.assertEqual(result["tokens"],720)

    def test_published_totals(self):
        import json
        from pathlib import Path
        results = json.loads(Path(__file__).with_name("results-21.json").read_text())
        for arm in ("plain", "structured"):
            row = results[arm]
            self.assertEqual(len(row["batches"]),6)
            self.assertEqual(row["tokens"], sum(b["inputs"]+b["outputs"] for b in row["batches"]))
            for key, total in [("outcomes","accepted"), ("normalized_outcomes","normalized_passed")]:
                self.assertEqual(set(row[key]), {str(t["id"]) for t in TASKS})
                self.assertEqual(row[total], list(row[key].values()).count("pass"))

    def test_reject(self):
        from grade_orders import normalized
        fenced = '```json\n["a","b","c","d","e"]\n```'
        self.assertIsNone(decode(fenced))
        self.assertEqual(normalized(fenced),list("abcde"))
        self.assertIsNone(normalized("outside"+fenced))
        self.assertIsNone(decode("not JSON"))
        self.assertIsNone(decode('["incomplete"]'))
        with closing(database()) as db:
            for stmt, expected in [("delete from entries", "contract"),
                                   ("select 42 from entries where tenant=?", "wrong-result"),
                                   ("select sum(tokens) from calls where tenant=?", "sql-error")]:
                self.assertEqual(evaluate(db,TASKS[0],stmt),expected)
