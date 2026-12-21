"""Plan disjoint execution from an owner-approved snapshot. Does not claim or launch work."""
import json
from pathlib import Path
import sys
from route import route
from skill_router import select

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/".agents/skills/skill-policy-engine"))
from check import check, unique, writer_scope


from startup import dashboard, read


def plan(queue, profile=None):
    settings = dashboard(read() if profile is None else profile)
    busy, owners, result, seen = [], set(), [], set()
    claimed = 0
    budget = {key: queue["remaining"][key] for key in ("tokens", "micros")}
    if any(type(v) is not int or v < 0 for v in budget.values()):
        raise ValueError("Invalid remaining budget")
    for task in queue["tasks"]:
        order = task["order"]
        if order["id"] in seen:
            raise ValueError("Duplicate order")
        seen.add(order["id"])
        if task["state"] == "claimed":
            busy.extend(writer_scope(order))
            owners.add(order["owner"].strip().casefold())
            claimed += 1
    for task in queue["tasks"]:
        if claimed + len(result) >= settings["writers"] or task["state"] != "approved":
            continue
        order = task["order"]
        selection = select(order, mode=settings["mode"])
        scope = writer_scope(order)
        if order["owner"].strip().casefold() in owners or any(x == y or x in y.parents or y in x.parents
                                           for x in scope for y in busy):
            continue
        reviewer = task["reviewer"]
        if not isinstance(reviewer, str) or not reviewer.strip() or reviewer.strip().casefold() == order["owner"].strip().casefold():
            raise ValueError("Independent reviewer required")
        choice = route(task["routing"])
        model, = [m for m in task["routing"]["models"] if m["id"] == choice]
        if any(model[k] > limit for k, limit in budget.items()):
            continue
        for k in budget:
            budget[k] -= model[k]
        busy.extend(scope)
        owners.add(order["owner"].strip().casefold())
        result.append(dict(id=order["id"], owner=order["owner"], reviewer=reviewer,
                           model=choice, **selection))
    return result


if __name__ == "__main__":
    result = plan(json.loads(Path(sys.argv[1]).read_text(), object_pairs_hook=unique))
    if result:
        print(json.dumps(result, indent=2))
