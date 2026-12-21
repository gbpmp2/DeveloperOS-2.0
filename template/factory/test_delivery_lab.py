import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from delivery_lab import compare, diagnose, cases, HEADER, context
from pilot22 import dispatch
from test_regression22 import references


class Delivery(unittest.TestCase):
    def test_boundary(self):
        data = next(cases())[2]
        for expr, reason in [('paid > due+1','boundary'), ('False','behavior'),
                             ('abs(paid)','unsupported'), ('paid','type'),
                             ('missing','name'), ('paid +','syntax')]:
            self.assertEqual(diagnose(data, expr), reason)

    def test_pair(self):
        orders = list(cases())
        refs = list(references())
        calls = [dict(prompt=context(HEADER,tuple(t for _,t,_ in orders[i:i+10])),
                      response=json.dumps(refs[i:i+10]), prompt_eval_count=100,
                      eval_count=100, cost_micros=10) for i in range(0,150,10)]
        pair = [dict(model='fixture-a',calls=calls),
                dict(model='fixture-b',calls=[dict(c,response='[]') for c in calls])]
        scores = compare(pair)
        self.assertEqual(scores['fixture-a']['accepted'],150)
        self.assertEqual(scores['fixture-a']['micros_per_pass'],1)
        self.assertIsNone(scores['fixture-b']['micros_per_pass'])
        calls[0]['prompt'] = 'changed'
        with self.assertRaises(ValueError):
            compare(pair)

    def test_crash(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'call.json'
            code = """import os,sys
from pathlib import Path
from pilot22 import dispatch
dispatch(Path(sys.argv[1]), 'p', lambda: os._exit(42))
"""
            proc = subprocess.run([sys.executable,'-B','-c',code,str(path)],
                                  cwd=Path(__file__).parent, timeout=20)
            self.assertEqual(proc.returncode,42)
            with self.assertRaises(FileExistsError):
                dispatch(path,'p',self.fail)
            done = Path(tmp)/'done.json'
            dispatch(done,'p',lambda:dict(response='ok',prompt_eval_count=1,eval_count=1))
            self.assertEqual(dispatch(done,'p',self.fail),'ok')
            with self.assertRaises(ValueError):
                dispatch(done,'other',self.fail)
