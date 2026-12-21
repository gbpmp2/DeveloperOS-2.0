import unittest
from assurance24 import minor_units, review
from benchmark24 import score, oracle


class Assurance(unittest.TestCase):
    def test_currency(self):
        for code, digits in [("USD",2),("JPY",0),("KWD",3),("EUR",2)]:
            for cents in range(-110,111):
                whole, part = divmod(abs(cents), 10**digits)
                text = ("-" if cents<0 else "") + str(whole)
                if digits:
                    text += "." + str(part).zfill(digits)
                self.assertEqual(minor_units(text,code), cents)
        for text in ["1.005", "-0.005", "1e2", "NaN", 1.2]:
            with self.assertRaises(ValueError):
                minor_units(text,"USD")

    def test_consensus_cannot_override_tests(self):
        sha = "a"*40
        evidence = dict(sha=sha,author_digest="a"*64,tests_sha=sha,passed=True,
                        reviews=[dict(digest="b"*64,sha=sha,decision="pass",evidence="run/7")],
                        accepted=2,currency="USD",receipts=[
                            dict(kind=k,id=k,currency="USD",micros=100)
                            for k in ("model","repair","ci","infrastructure","labor")])
        self.assertEqual(review(evidence)["micros_per_accepted"],250)
        self.assertEqual(review(evidence)["decision"],"manual-review")
        for patch in [dict(author_digest="b"*64),dict(reviews=[]),dict(passed=False),
                      dict(tests_sha="b"*40),dict(receipts=[]),dict(accepted=0)]:
            self.assertEqual(review(dict(evidence,**patch))["decision"],"hold")
        with self.assertRaises(ValueError):
            review(dict(evidence,receipts=evidence["receipts"]*2))

    def test_benchmark(self):
        self.assertEqual(list(oracle()),[201,200,201,409,201,400,400,201])
        self.assertTrue(score([0,*oracle()])["rejected_bug"])
        self.assertFalse(score([1,*oracle()])["rejected_bug"])
