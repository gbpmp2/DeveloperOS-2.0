"""Local-only expression benchmark. No generated code execution."""
import ast
import itertools
import json
import operator as op
from pathlib import Path
import sys
from urllib.request import urlopen

from adaptive import solve, regressions

OPS = {ast.Eq: op.eq, ast.NotEq: op.ne, ast.Gt: op.gt, ast.Lt: op.lt,
       ast.GtE: op.ge, ast.LtE: op.le, ast.Add: op.add, ast.Sub: op.sub}
HEADER = ("Return only a JSON array of Python boolean expression strings, one per line item in order. "
          "Use only the two named integer variables, integer literals, comparisons, + - and or not.")
MODEL = "gemma3:27b"
URL = "http://127.0.0.1:11434/api/"
DIGEST = "a418f5838eaf7fe2cfe0a3046c8384b68ba43a4435542c942f9db00a5f342203"


def interpret(node, env):
    def read(child):
        return interpret(child, env)
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.Constant) and type(node.value) in (int, bool):
        return node.value
    if isinstance(node, ast.BoolOp):
        return (all if isinstance(node.op, ast.And) else any)(list(map(read, node.values)))
    if isinstance(node, ast.UnaryOp):
        return {ast.Not: op.not_, ast.USub: op.neg}[type(node.op)](read(node.operand))
    if isinstance(node, ast.BinOp):
        return OPS[type(node.op)](read(node.left), read(node.right))
    if isinstance(node, ast.Compare):
        vals = list(map(read, [node.left] + node.comparators))
        return all(OPS[type(k)](a, b) for k, a, b in zip(node.ops, vals, vals[1:]))
    raise ValueError("unsupported")


def cases():
    for product, x, y in [('ledger','paid','due'), ('inference','used','quota'),
                          ('membership','seats','capacity')]:
        for n in range(1, 6):
            rules = [
                (f'{x} exceeds {y} by at least {n}', lambda a,b: a-b >= n),
                (f'{x} is strictly below {y} and at least {n}', lambda a,b: n <= a < b),
                (f'{x} plus {y} is at most {n}', lambda a,b: a+b <= n),
                (f'{x} equals {y} or {y} is below {n}', lambda a,b: a == b or b < n),
                (f'{x} within {n} of {y} inclusive', lambda a,b: abs(a-b) <= n),
                (f'{x} is positive and {y} minus {x} exceeds {n}', lambda a,b: a > 0 and b-a > n),
                (f'exactly one of {x} and {y} exceeds {n}', lambda a,b: (a>n) != (b>n)),
                (f'neither {x} nor {y} reaches {n}', lambda a,b: max(a,b)<n),
                (f'{x} is {n} short of {y} exactly', lambda a,b: b-a == n),
                (f'{x} differs from {y} and their sum exceeds {n}', lambda a,b: a != b and a+b>n)]
            for text, oracle in rules:
                yield product, text, [({x:a,y:b}, oracle(a,b)) for a,b in
                                      itertools.product(range(-2, 10), repeat=2)]


def grade(fixtures, value):
    try:
        tree = ast.parse(value.strip(), mode='eval').body
        results = [interpret(tree, env) is expected for env, expected in fixtures]
        return 'pass' if all(results) else 'behavior'
    except (ValueError, KeyError, SyntaxError, TypeError, RecursionError):
        return 'syntax'


def dispatch(path, prompt, send):
    """One worker per directory. A lost response requires reconciliation."""
    if path.exists():
        saved = json.loads(path.read_text())
        if saved["prompt"] != prompt:
            raise ValueError("stale checkpoint")
        return saved["response"]
    with path.with_suffix(".claim").open("x"):
        result = send()
        saved = {k:result[k] for k in ["response","prompt_eval_count","eval_count"]}
        staging = path.with_suffix(".partial")
        staging.write_text(json.dumps(dict(saved, prompt=prompt)))
        staging.replace(path)
    return saved["response"]


def run(folder, guided=False):
    if guided:
        from delivery_lab import diagnose, HINTS
        folder = folder / "guided"
    folder.mkdir(parents=True, exist_ok=True)
    models = json.load(urlopen(URL+'tags', timeout=10))['models']
    if not any(m['name']==MODEL and m['digest']==DIGEST for m in models):
        raise ValueError('local model changed')
    orders = list(cases())
    for start in range(0,150,10):
        batch = orders[start:start+10]
        tasks = [item[1] for item in batch]
        def generate(prompt, attempt):
            path = folder / f'{start}-{attempt}.json'
            body = dict(model=MODEL, prompt=prompt, stream=False, format=dict(type='array', items=dict(type='string'),
                                    minItems=prompt.count('\n'), maxItems=prompt.count('\n')),
                        options=dict(seed=7, temperature=0, num_predict=512))
            return dispatch(path, prompt, lambda: json.load(
                urlopen(URL+'generate', json.dumps(body).encode(), timeout=360)))

        def check(i, value):
            if not guided:
                return grade(batch[i][2], value)
            reason = diagnose(batch[i][2], value)
            return reason if reason == "pass" else reason + ": " + HINTS[reason]

        history = solve(HEADER, tasks, generate, check)
        print(start,history,flush=True)
        (folder/f'{start}.out').write_text(json.dumps(history))


if __name__ == '__main__':
    run(Path(sys.argv[1]), guided=sys.argv[2:] == ["--guided"])
