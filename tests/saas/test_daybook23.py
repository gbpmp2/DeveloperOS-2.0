"""Daybook 2.3. Only synthetic requests leave the fixture, never session keys."""
import json
from pathlib import Path
import sys
import time
import unittest
from urllib.request import urlopen

import test_ledger

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "template/factory"))
from venture23 import compile_orders

BASE = dict(reference="March", cents=8000, key="task-001")
CASES = [
    ("unknown", None, 401), ("unknown", BASE, 401), ("a", None, 200),
    ("a", BASE, 201), ("a", BASE, 200), ("a", dict(BASE, cents=1), 409),
    ("b", BASE, 201), ("b", dict(BASE, workspace="a"), 400),
    ("a", dict(BASE, cents=0), 400), ("a", dict(BASE, cents=True), 400),
    ("a", dict(BASE, cents=1.5), 400), ("a", dict(BASE, reference=" "), 400),
    ("a", dict(BASE, reference="X"*81), 400), ("a", dict(BASE, key="short"), 400),
    ("a", dict(BASE, key="task-002", cents=-2000), 201),
    ("a", dict(BASE, key="task-002", cents=-2000), 200),
    ("b", dict(BASE, key="task-002", cents=100000001), 400),
    ("b", dict(BASE, key="task-002", cents=100000000), 201),
    ("a", None, 200), ("b", None, 200)]


def plan():
    return dict(actor="bookkeeper", entry="Daybook", friction="lost confirmations",
                workaround="manual reconciliation", metric="duplicate writes",
                baseline=1, target=0, source="synthetic retry scenario", requirement="DB@23",
                slices=[dict(id="DB23", feedback="retry", owner="pilot",
                             rollback="discard disposable DB", excluded="real payments",
                             blueprint="Daybook", scope=["tests/saas/ledger.py","tests/saas/app.js"],
                             risks=["tenant","api","ui","billing","auth"],
                             cases=[dict(id=str(i), given=user, action=json.dumps(body) if body else "GET",
                                         expected=str(status), check=f"daybook.{i}")
                                    for i,(user,body,status) in enumerate(CASES)])])


class Daybook(unittest.TestCase):
    def test_sequence(self):
        order = compile_orders(plan())[0]["order"]
        self.assertEqual(len(order["checks"]), 20)
        fixture = test_ledger.LedgerTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        times = []
        for i,(user,body,_) in enumerate(CASES):
            t = time.perf_counter()
            status, data = fixture.call(getattr(fixture,user,"unknown"), body)
            times.append((time.perf_counter()-t)*1000)
            self.assertEqual(status, CASES[i][2], i)
            if i in (18,19):
                self.assertEqual(data["balance"], 6000 if i == 18 else 100008000)
                self.assertEqual(len(data["entries"]), 2)
        print(json.dumps(dict(status_matches=len(times), p95_ms=round(sorted(times)[18],2))))


def predict():
    url = "http://127.0.0.1:11434/api/"
    model = "gemma3:27b"
    digest = next(m["digest"] for m in json.load(urlopen(url+"tags",timeout=5))["models"]
                  if m["name"] == model)
    prompt = ("Predict HTTP status codes in order for this initially empty ledger. "
              "a,b are separate authorized workspaces, unknown gets 401. null means GET 200. "
              "POST requires exactly reference (1-80 trimmed printable characters), cents "
              "(nonzero integer, no bool, absolute maximum 100000000), key (8-64 alphanumeric "
              "or hyphen). Validate first, invalid 400. New per workspace key 201, identical "
              "replay 200, conflicting payload 409. Return JSON array of 20 integers. "
              + json.dumps([(user,body) for user,body,_ in CASES],separators=(',',':')))
    body = dict(model=model, prompt=prompt, stream=False,
                format=dict(type="array",items=dict(type="integer"),minItems=20,maxItems=20),
                options=dict(seed=7,temperature=0,num_predict=160))
    result = json.load(urlopen(url+"generate",json.dumps(body).encode(),timeout=360))
    predicted = json.loads(result["response"])
    if len(predicted)!=20 or not all(type(x) is int for x in predicted):
        raise ValueError("invalid prediction")
    print(json.dumps(dict(model=model,digest=digest,predictions=predicted,
                          correct=sum(p==c[2] for p,c in zip(predicted,CASES)),
                          input_tokens=result["prompt_eval_count"],output_tokens=result["eval_count"],
                          seconds=result["total_duration"]/1e9)))


def code_trial():
    from pilot22 import grade, MODEL, DIGEST, URL
    models = json.load(urlopen(URL+"tags",timeout=5))["models"]
    if not any(m["name"] == MODEL and m["digest"] == DIGEST for m in models):
        raise ValueError("model changed")
    prompt = ("JSON array of three Python boolean expression strings using only variable x, "
              "integers, comparisons, and/or. No functions. In order implement Daybook rules: "
              "1 valid cents, integer x nonzero magnitude at most 100000000. "
              "2 valid trimmed reference length x from 1 through 80 inclusive. "
              "3 valid key length x from 8 through 64 inclusive.")
    body = dict(model=MODEL,prompt=prompt,stream=False,options=dict(seed=7,temperature=0,num_predict=128),
                format=dict(type="array",items=dict(type="string"),minItems=3,maxItems=3))
    result = json.load(urlopen(URL+"generate",json.dumps(body).encode(),timeout=360))
    expressions = json.loads(result["response"])
    if len(expressions) != 3:
        raise ValueError("missing expression")
    fixture = test_ledger.LedgerTests()
    fixture.setUp()
    try:
        scores = []
        for field, values, expr in zip(("cents","reference","key"),
                ([-100000001,-100000000,-1,0,1,100000000,100000001],
                 [0,1,2,79,80,81], [0,7,8,9,63,64,65]), expressions):
            rows = []
            for x in values:
                item = dict(BASE,key=f"trial-{len(scores)}-{len(rows)}")
                item[field] = x if field=="cents" else "a"*x
                status, _ = fixture.call(fixture.a,item)
                if status not in (201,400):
                    raise ValueError("unexpected fixture response")
                rows.append(({"x":x},status==201))
            scores.append(grade(rows,expr))
        print(json.dumps(dict(scores=scores,input_tokens=result["prompt_eval_count"],
                              output_tokens=result["eval_count"],seconds=result["total_duration"]/1e9)))
    finally:
        fixture.doCleanups()


if __name__ == "__main__":
    if sys.argv[1:] == ["--predict"]:
        predict()
    elif sys.argv[1:] == ["--code"]:
        code_trial()
    else:
        unittest.main()
