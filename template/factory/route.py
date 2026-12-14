"""Choose an eligible candidate from trusted product configuration. No API calls."""
import json
import sys
from pathlib import Path


def route(plan):
    def amount(value):
        if type(value) is not int or value < 0:
            raise ValueError("use nonnegative integer units")
        return value

    limits = {}
    for unit in ("micros", "tokens"):
        limits[unit] = (amount(plan["cap"][unit]) - amount(plan["spent"][unit])
                        - amount(plan["reserve"][unit]))
    if min(limits.values()) <= 0:
        raise ValueError("exhausted budget")
    if not isinstance(plan["task"], str) or not plan["task"].strip():
        raise ValueError("missing task")
    policy = plan["policy"]
    if not isinstance(policy, str) or not policy.strip():
        raise ValueError("missing data policy")
    unavailable = plan.get("unavailable", [])
    if not isinstance(unavailable, list) or any(
        not isinstance(item, str) or not item.strip() for item in unavailable
    ):
        raise ValueError("unavailable must be a list of model IDs")
    options = []
    for model in plan["models"]:
        if model["approved"] is not True or model["policy"] != policy:
            continue
        if model["evaluated"] is not True or model["task"] != plan["task"]:
            continue
        if not isinstance(model["id"], str) or not model["id"].strip():
            raise ValueError("missing model ID")
        if model["id"] in unavailable:
            continue
        if all(amount(model[k]) <= limits[k] for k in limits):
            options.append((model["micros"], model["tokens"], model["id"]))
    if not options:
        raise ValueError("no eligible route")
    return min(options)[2]


if __name__ == "__main__":
    try:
        print(json.dumps({"model": route(json.loads(Path(sys.argv[1]).read_text()))}))
    except (ValueError, KeyError, TypeError, OSError, IndexError) as exc:
        sys.exit(f"Routing blocked: {exc}")
