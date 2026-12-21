"""Opt-in diagnostics and paired, offline first-pass comparisons."""
import ast
import json
from pathlib import Path
import sys

from pilot22 import cases, interpret, HEADER
from adaptive import unpack, context

HINTS = {
    "boundary": "check equality at inclusive and strict limits",
    "unsupported": "use comparisons and arithmetic only; expand absolute differences as two inequalities",
    "syntax": "return a single valid Python expression",
    "name": "use only the two named variables",
    "type": "return a boolean, not a number",
    "behavior": "check both sides of the condition",
}


def diagnose(fixtures, value):
    try:
        tree = ast.parse(value.strip(), mode="eval").body
    except (SyntaxError, ValueError, RecursionError):
        return "syntax"
    if any(isinstance(n, ast.Call) for n in ast.walk(tree)):
        return "unsupported"
    if any(isinstance(n, ast.Name) and n.id not in fixtures[0][0] for n in ast.walk(tree)):
        return "name"
    try:
        rows = {tuple(env.values()): (interpret(tree, env), expected)
                for env, expected in fixtures}
    except (KeyError, TypeError, ValueError, RecursionError):
        return "unsupported"
    if any(type(actual) is not bool for actual, _ in rows.values()):
        return "type"
    wrong = [point for point, (actual, expected) in rows.items() if actual != expected]
    if not wrong:
        return "pass"
    for x, y in wrong:
        neighbors = [(x+1,y), (x-1,y), (x,y+1), (x,y-1)]
        if not any(p in rows and rows[p][1] != rows[x,y][1] for p in neighbors):
            return "behavior"
    return "boundary"


def compare(runs):
    orders = list(cases())
    summary = {}
    for run in runs:
        model = run["model"]
        if not model.strip() or model in summary or len(run["calls"]) != 15:
            raise ValueError("require distinct model revisions and 15 matched calls")
        passed = tokens = cost = 0
        for i, call in enumerate(run["calls"]):
            batch = orders[i*10:i*10+10]
            if call["prompt"] != context(HEADER, tuple(t for _, t, _ in batch)):
                raise ValueError("unmatched prompt")
            for key in ("prompt_eval_count", "eval_count", "cost_micros"):
                if type(call[key]) is not int or call[key] < 0:
                    raise ValueError("invalid meter")
            tokens += call["prompt_eval_count"] + call["eval_count"]
            cost += call["cost_micros"]
            try:
                values = unpack(call["response"], 10)
            except (ValueError, RecursionError):
                continue
            passed += sum(diagnose(order[2], value) == "pass"
                          for order, value in zip(batch, values))
        summary[model] = dict(accepted=passed, tasks=150, tokens=tokens, micros=cost,
                              micros_per_pass=cost/passed if passed else None,
                              tokens_per_pass=tokens/passed if passed else None)
    if len(summary) < 2:
        raise ValueError("need two models")
    return summary


if __name__ == "__main__":
    print(json.dumps(compare([json.loads(Path(p).read_text()) for p in sys.argv[1:]])))
