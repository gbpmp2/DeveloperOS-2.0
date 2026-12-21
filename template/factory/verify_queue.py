"""Exercise the real planner with synthetic orders. Emit JSON only on success."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path

from startup import read as read_profile
from queue_plan import plan

FIXTURE = Path(__file__).with_name("queue.example.json")


def verify():
    sample = json.loads(FIXTURE.read_text())
    candidate = sample["tasks"][0]
    claim = deepcopy(candidate)
    claim["state"] = "claimed"
    claim["order"].update(id="busy", owner="other", scope=["src"])
    sample["tasks"].append(claim)
    invalid = 0
    for field, value in (("scope", []), ("scope", "src"), ("scope", [" "]),
                         ("scope", [None]), ("scope", ["../src"]), ("owner", " "),
                         ("id", ""), ("scope", ["src."])):
        broken = deepcopy(sample)
        broken["tasks"][1]["order"][field] = value
        try:
            plan(broken, dict(read_profile(), mode='growth'))
        except ValueError:
            invalid += 1
        else:
            raise RuntimeError(f"Accepted malformed claim {field}={value!r}")

    # Independent oracle for a fixed candidate writing src/invites.py.
    paths = {"src": True, "SRC/invites.py": True, "src/invites.py/test": True,
             "src/other": False, "src2": False, "tests": False}
    cases = allowed = 0
    for path, same, reverse, tokens, micros in product(
            paths, (False, True), (False, True), (1999, 2000), (39999, 40000)):
        claim["order"].update(scope=[path], owner=" TEAM-A " if same else "other")
        sample["tasks"] = [claim, candidate] if reverse else [candidate, claim]
        sample["remaining"].update(tokens=tokens, micros=micros)
        expected = not (paths[path] or same) and tokens >= 2000 and micros >= 40000
        actual = [row["id"] for row in plan(sample, dict(read_profile(), mode='growth'))]
        if actual != (["WO-42"] if expected else []):
            raise RuntimeError(f"Unexpected plan {actual} for {path, same, reverse, tokens, micros}")
        cases += 1
        allowed += int(expected)
    return {"fixture": FIXTURE.name, "invalid_claims_rejected": invalid,
            "combinations": cases, "scheduled": allowed, "held": cases - allowed}


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True))
