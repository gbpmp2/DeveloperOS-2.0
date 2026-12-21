"""Bounded work batches. The caller owns the oracle and inference budget."""
import hashlib
import json
from functools import lru_cache


@lru_cache(maxsize=64)
def context(header, tasks):
    return header + "\n" + "\n".join(tasks)


def unpack(raw, size):
    text = raw.strip()
    if text.startswith("```json\n") and text.endswith("\n```"):
        text = text[8:-4]
    if len(text) > 32768:
        raise ValueError("oversized")
    values = json.loads(text)
    if (type(values) is not list or len(values) != size or
            any(type(x) is not str or not x.strip() or len(x) > 256 for x in values)):
        raise ValueError("contract")
    return values


def solve(header, tasks, generate, check):
    pending = list(range(len(tasks)))
    history = [[] for _ in tasks]
    for attempt in range(2):
        if not pending:
            break
        selected = tuple(tasks[i] + (" [fix " + history[i][-1] + "]" if attempt else "")
                         for i in pending)
        raw = generate(context(header, selected), attempt)
        try:
            values = unpack(raw, len(selected))
        except (ValueError, RecursionError):
            values = [None] * len(selected)
        for i, value in zip(pending, values):
            history[i].append("format" if value is None else check(i, value))
        pending = [i for i in pending if history[i][-1] != "pass"]
    return history


def regressions(tasks, histories):
    if len(tasks) != len(histories):
        raise ValueError("missing outcomes")
    return {hashlib.sha256(task.encode()).hexdigest(): outcomes
            for task, outcomes in zip(tasks, histories) if outcomes[0] != "pass"}


def scoped_context(header, paths, snippets, limit):
    """Cache exact trusted excerpts only. Reject overflow rather than truncate."""
    selected = tuple(path + "\n" + snippets[path] for path in sorted(set(paths)))
    if len(header) + sum(len(s)+1 for s in selected) > limit:
        raise ValueError("context exceeds character cap")
    return context(header, selected)


def replay_failures(index, tasks, verify):
    """Require every historical failure to have a current passing oracle."""
    known = {hashlib.sha256(task.encode()).hexdigest(): task for task in tasks}
    missing = set(index) - set(known)
    if missing:
        raise ValueError("missing regression tasks")
    return sorted(key for key in index if verify(known[key]) != "pass")
