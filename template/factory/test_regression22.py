"""Check pilot evidence and replay regressions against reference predicates."""
import json
from pathlib import Path
import unittest

from adaptive import regressions, replay_failures
from pilot22 import cases, grade


def references():
    for x, y in [('paid','due'), ('used','quota'), ('seats','capacity')]:
        for k in range(1, 6):
            yield from (
                f'{x} >= {y} + {k}',
                f'{x} >= {k} and {y} > {x}',
                f'{x} <= {k} - {y}',
                f'{y} < {k} or {x} == {y}',
                f'{y} - {k} <= {x} <= {y} + {k}',
                f'{y} > {x} + {k} and {x} > 0',
                f'({x} > {k}) != ({y} > {k})',
                f'not ({x} >= {k} or {y} >= {k})',
                f'{x} + {k} == {y}',
                f'{x} + {y} > {k} and {x} != {y}')


class PilotRegression(unittest.TestCase):
    def test_replay(self):
        evidence = json.loads(Path(__file__).with_name("results22.json").read_text())
        tasks = list(cases())
        outcomes = [evidence["outcomes"][str(i)] for i in range(150)]
        index = regressions([t for _, t, _ in tasks], outcomes)
        self.assertEqual(index, evidence["regression_index"])
        self.assertEqual(evidence["first"], 150-len(index))
        self.assertEqual(evidence["final"], sum(o[-1]=="pass" for o in outcomes))
        self.assertEqual(evidence["tokens"], sum(i+o for _, i, o in evidence["calls"]))
        accepted = {text: grade(fixtures, ref)
                    for (_, text, fixtures), ref in zip(tasks, references())}
        self.assertEqual(len(accepted), 150)
        self.assertEqual(replay_failures(index, list(accepted), accepted.get), [])
        self.assertEqual(set(accepted.values()), {"pass"})

    def test_inclusive_threshold(self):
        fixtures = next(cases())[2]
        self.assertEqual(grade(fixtures, "paid > due + 1"), "behavior")
        self.assertEqual(grade(fixtures, "paid >= due + 1"), "pass")
