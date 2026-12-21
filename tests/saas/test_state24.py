"""Compare real HTTP writes and balances to a separate tenant ledger."""
from pathlib import Path
import random
import sys
import unittest

import test_ledger

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "template/factory"))
from benchmark24 import EVENTS, oracle


class Stateful(unittest.TestCase):
    def test_replay(self):
        fixture = test_ledger.LedgerTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        tokens = {"A":fixture.a, "B":fixture.b}
        books = {"A":{}, "B":{}}
        rng = random.Random(24)
        generated = [(rng.choice("AB"), str(i), n) for i,n in enumerate(
            [-100000001,-100000000,-1,0,1,100000000,100000001,True,1.5])]
        for i in range(25):
            tenant = rng.choice("AB")
            n = rng.randint(1,100000000)
            generated.extend([(tenant, f"plus{i}", n), (tenant, f"plus{i}", n),
                              (tenant, f"plus{i}", -n), (tenant, f"minus{i}", -n)])
        statuses = []
        for tenant,key,n in EVENTS + generated:
            book = books[tenant]
            if type(n) is not int or n == 0 or not -100000000 <= n <= 100000000:
                expected = 400
            elif key in book:
                expected = 200 if book[key] == n else 409
            else:
                expected = 201
                book[key] = n
            body = dict(reference="Invoice",key="invoice-"+key,cents=n)
            actual = fixture.call(tokens[tenant],body)[0]
            self.assertEqual(actual,expected,(tenant,key,n))
            statuses.append(actual)
            for name,token in tokens.items():
                status,data = fixture.call(token)
                self.assertEqual(status,200)
                self.assertEqual(data["balance"],sum(books[name].values()))
                self.assertEqual(len(data["entries"]),min(len(books[name]),25))
        self.assertEqual(statuses[:len(EVENTS)],list(oracle()))
