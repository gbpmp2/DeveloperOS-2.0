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

    def test_reject(self):
        self.assertIsNone(decode("not JSON"))
        self.assertIsNone(decode('["incomplete"]'))
        with closing(database()) as db:
            for stmt, expected in [("delete from entries", "contract"),
                                   ("select 42 from entries where tenant=?", "wrong-result"),
                                   ("select sum(tokens) from calls where tenant=?", "sql-error")]:
                self.assertEqual(evaluate(db,TASKS[0],stmt),expected)
