"""Regrade private checkpoints. Publish counts and task fingerprints only."""
import json
from pathlib import Path
import sys

from adaptive import regressions, solve
from pilot22 import cases, grade, HEADER, DIGEST


def report(folder):
    orders = list(cases())
    records = {}
    calls = []
    for start in range(0, 150, 10):
        batch = orders[start:start+10]
        tasks = [text for _, text, _ in batch]

        def replay(prompt, attempt):
            data = json.loads((folder / f'{start}-{attempt}.json').read_text())
            if data['prompt'] != prompt:
                raise ValueError("stale checkpoint")
            calls.append([attempt, data['prompt_eval_count'], data['eval_count']])
            return data['response']

        outcomes = solve(HEADER, tasks, replay, lambda i, value: grade(batch[i][2], value))
        if outcomes != json.loads((folder / f'{start}.out').read_text()):
            raise ValueError("grader drift")
        records.update({str(start+i): result for i, result in enumerate(outcomes)})
    histories = list(records.values())
    return dict(digest=DIGEST, calls=calls, outcomes=records,
                first=sum(h[0]=='pass' for h in histories),
                final=sum(h[-1]=='pass' for h in histories),
                tokens=sum(x+y for _,x,y in calls),
                regression_index=regressions([t for _,t,_ in orders], histories))


if __name__ == '__main__':
    print(json.dumps(report(Path(sys.argv[1])), indent=2))
