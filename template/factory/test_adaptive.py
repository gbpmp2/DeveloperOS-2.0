import unittest
from adaptive import context, solve, regressions, unpack
from pilot22 import cases, grade
from route import route


class Adaptive(unittest.TestCase):
    def test_contract(self):
        self.assertEqual(unpack('```json\n["a"]\n```', 1), ["a"])
        for raw in ('{}', '["a","b"]', '[1]', '[""]', 'prefix ["a"]'):
            with self.assertRaises(ValueError):
                unpack(raw, 1)

    def test_retry_and_memory(self):
        prompts = []
        def call(prompt, attempt):
            prompts.append(prompt)
            return ('["yes","no"]', '["yes"]')[attempt]
        tasks = ["first", "second"]
        history = solve("header", tasks, call,
                        lambda i, v: "pass" if v == "yes" else "behavior")
        self.assertEqual(history, [["pass"], ["behavior", "pass"]])
        self.assertNotIn("first", prompts[1])
        self.assertEqual(len(regressions(tasks, history)), 1)
        self.assertEqual(solve("", ["one"], lambda *_: "{}", None),
                         [["format", "format"]])
        self.assertNotEqual(context("h", ("a",)), context("h", ("b",)))

    def test_routing(self):
        plan = dict(task="sql", policy="local", unavailable=[],
                    cap=dict(micros=10, tokens=100), spent=dict(micros=0, tokens=0),
                    reserve=dict(micros=0, tokens=0),
                    models=[dict(id=name, micros=cost, tokens=20, approved=True,
                                 policy="local", evaluated=True, task="sql")
                            for name, cost in [("a", 2), ("b", 3)]])
        self.assertEqual(route(plan), "a")
        plan["history"] = {"sql": {"a": dict(attempts=10, accepted=4),
                                   "b": dict(attempts=10, accepted=9)}}
        self.assertEqual(route(plan), "b")
        plan["unavailable"] = ["b"]
        self.assertEqual(route(plan), "a")

    def test_interpreter(self):
        orders = list(cases())
        self.assertEqual(len(set(t for _, t, _ in orders)), 150)
        fixtures = orders[0][2]
        self.assertEqual(len(fixtures), 144)
        self.assertEqual(grade(fixtures, "paid > due"), "pass")
        self.assertEqual(grade(fixtures, "paid >= due"), "behavior")
        self.assertEqual(grade(fixtures, "open('x')"), "syntax")

    def test_scoping_and_regressions(self):
        from adaptive import scoped_context, replay_failures
        self.assertEqual(scoped_context("H", ["a","a"], {"a":"x","b":"y"}, 5), "H\na\nx")
        with self.assertRaises(ValueError):
            scoped_context("H", ["a"], {"a":"xx"}, 5)
        index = regressions(["task"], [["behavior","pass"]])
        self.assertEqual(replay_failures(index, ["task"], lambda _: "pass"), [])
        self.assertEqual(replay_failures(index, ["task"], lambda _: "syntax"), list(index))
        with self.assertRaises(ValueError):
            replay_failures(index, [], lambda _: "pass")
