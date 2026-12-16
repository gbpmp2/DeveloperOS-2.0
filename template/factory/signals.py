"""Read local evidence. Never send data, grant approval or update a skill."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path
import re
import sys

from harness_cost import unique
from evidence import count, require, text

TYPES = {"scope", "verification", "quality", "security", "cost", "accessibility", "reliability"}
COUNTS = ("input_tokens", "output_tokens", "cache_read_tokens", "cache_write_tokens")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def costs(path, mapping):
    # Explicit allowlist. Associate each session with one task, never log paths or prompts.
    selected = {}
    tasks = mapping["tasks"]
    require(isinstance(tasks, list) and tasks, "tasks")
    names = set()
    for row in tasks:
        name = text(row, "task")
        require(name not in names and type(row["accepted"]) is bool, "task")
        names.add(name)
        ids = row["sessions"]
        require(isinstance(ids, list) and ids, "missing session")
        for sid in ids:
            require(isinstance(sid, str) and sid.strip() and sid not in selected, "ambiguous session")
            selected[sid] = name
    latest = {}
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            if not line.strip():
                continue
            item = json.loads(line, object_pairs_hook=unique, parse_float=Decimal)
            sid = item["session_id"]
            if sid not in selected:
                continue
            stamp = datetime.fromisoformat(text(item, "timestamp"))
            require(stamp.tzinfo is not None, "missing timezone")
            usd = Decimal(str(item["estimated_cost_usd"]))
            require(usd.is_finite() and usd >= 0, "invalid cost")
            values = tuple(count(item,k) for k in COUNTS) + (usd,)
            if sid in latest:
                when, prior = latest[sid]
                if stamp == when:
                    require(prior == values, "ambiguous snapshot")
                elif stamp < when:
                    require(all(x <= y for x,y in zip(values,prior)), "counter reset")
                    continue
                else:
                    require(all(x >= y for x,y in zip(values,prior)), "counter reset")
            latest[sid] = stamp, values
    require(latest.keys() == selected.keys(), "incomplete session coverage")
    totals = Counter()
    by_task = Counter()
    for sid, (_, values) in latest.items():
        totals.update(dict(zip(COUNTS, values)))
        by_task[selected[sid]] += values[-1]
    total = sum(by_task.values())
    accepted = sum(row["accepted"] for row in tasks)
    inputs = totals["input_tokens"] + totals["cache_write_tokens"] + totals["cache_read_tokens"]
    return dict(tokens=totals, sessions=len(latest), estimated_usd=str(total),
                per_task_usd={k:str(v) for k,v in by_task.items()},
                cache_share=totals["cache_read_tokens"]/inputs if inputs else None,
                accepted=accepted, usd_per_accepted=str(total/accepted) if accepted else None)


def lessons(rows, project, export=False):
    # Rebuild from distinct events. Share only a fixed vocabulary after explicit review.
    groups = defaultdict(set)
    seen = {}
    for row in rows:
        require(text(row,"project") == project, "mixed projects")
        kind = text(row,"category")
        require(kind in TYPES, "unknown category")
        event = text(row,"event")
        signature = (kind,text(row,"journey"),text(row,"version"),text(row,"symptom"))
        require(event not in seen or seen[event] == row, "conflicting event")
        seen[event] = row
        if row.get("resolved") is True:
            continue
        if export and not (row.get("share") is True and row.get("verified") is True
                           and text(row,"reviewer").casefold() != text(row,"owner").casefold()
                           and text(row,"evidence")):
            continue
        groups[signature].add(event)
    if export:
        return sorted({key[0] for key,events in groups.items() if len(events) >= 2})
    return [dict(category=k[0], journey=k[1], version=k[2], symptom=k[3], occurrences=len(events),
                 next="propose regression" if len(events) >= 2 else "reproduce", authorized=False)
            for k,events in sorted(groups.items())]


def review(data, revision):
    from queue_plan import check
    order = data["order"]
    require(text(data,"reviewer").casefold() != text(order,"owner").casefold(), "self-review")
    require(data["revision"] == revision and data["decision"] == "pass", "review mismatch")
    text(data,"review_link")
    return dict(required=check(order,"verify",revision), next="manual review")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=["costs","feedback","share","review"])
    p.add_argument("file",type=Path)
    p.add_argument("scope",help="Cost log path, project key or expected Git revision")
    args = p.parse_args()
    try:
        data = read(args.file)
        if args.mode == "costs":
            result = costs(Path(args.scope).expanduser(), data)
        elif args.mode == "review":
            result = review(data,args.scope)
        else:
            result = lessons(data,args.scope,args.mode == "share")
    except (ValueError, TypeError, AttributeError, OSError, KeyError, ArithmeticError) as exc:
        p.error("Invalid or incomplete evidence (" + type(exc).__name__ + ")")
    print(json.dumps(result, sort_keys=True))
