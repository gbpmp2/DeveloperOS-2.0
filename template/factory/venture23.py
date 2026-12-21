"""Offline DeveloperOS 2.3 planning and evidence review. Never executes input."""
import argparse
import json
from pathlib import Path

from skill_router import select, unique


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, names):
    for key in names.split():
        require(isinstance(obj[key], str) and obj[key].strip(), key)


def count(n):
    require(type(n) is int and n >= 0, "expected unsigned integer")
    return n


def compile_orders(plan):
    fields(plan, "actor entry friction workaround metric source")
    require(count(plan["target"]) != count(plan["baseline"]), "unchanged goal")
    orders = []
    seen = set()
    for item in plan["slices"]:
        fields(item, "id feedback owner rollback excluded blueprint")
        require(item["id"] not in seen, "duplicate slice")
        seen.add(item["id"])
        order = {k: item[k] for k in "id feedback owner rollback excluded blueprint scope risks".split()}
        order.update(requirement=plan["requirement"], criteria={}, checks={},
                     dependencies={}, evidence={})
        for case in item["cases"]:
            fields(case, "id given action expected check")
            key = case["id"]
            require(key not in order["criteria"], "duplicate criterion")
            order["criteria"][key] = "Given {given}, when {action}, expect {expected}".format(**case)
            order["checks"][key] = case["check"]
        orders.append(dict(order=order, routing=select(order)))
    require(orders, "empty plan")
    return orders


def audit(plan, observed):
    orders = compile_orders(plan)
    keys = {row["order"]["id"] for row in orders}
    require(set(observed["results"]) == keys, "unmatched work orders")
    failures = []
    for item in plan["slices"]:
        result = observed["results"][item["id"]]
        require(set(result) == {c["id"] for c in item["cases"]}, "incomplete golden set")
        for case in item["cases"]:
            record = result[case["id"]]
            fields(record, "trace actual")
            if record["actual"] != case["expected"]:
                failures.append(dict(order=item["id"], case=case["id"], trace=record["trace"],
                                     reproduce=case["check"], owner=item["owner"]))
    return review(plan, observed, failures)


def labels(values):
    require(isinstance(values, list) and values and
            all(isinstance(v, str) and v.strip() for v in values), "invalid labels")
    return set(values)


def review(plan, obs, failures):
    policy = plan["policy"]
    require(plan["requirement"] == obs["requirement"], "stale requirement")
    blocked = ["golden"] if failures else []

    def gate(name, ok):
        if not ok:
            blocked.append(name)

    for name in ("edges", "permissions", "tokens"):
        gate(name, labels(obs[name]) <= labels(policy[name]))
    contract = policy["contract"]
    response = obs["response"]
    gate("contract", bool(contract) and isinstance(response, dict) and all(
        k in response and type(response[k]).__name__ == t for k,t in contract.items()))
    gate("context", count(obs["context_chars"]) <= count(policy["context_chars"]))
    gate("design", bool(policy["viewports"]) and
         set(policy["viewports"]) <= set(obs["viewports"]) and count(obs["serious_a11y"]) == 0)
    total, errors = count(obs["requests"]), count(obs["errors"])
    require(0 < total and errors <= total, "invalid sample")
    gate("telemetry", total >= count(policy["min_requests"]) and
         errors*10000 <= count(policy["max_error_bp"])*total and
         count(obs["p95_ms"]) <= count(policy["p95_ms"]))
    stages = [count(n) for n in policy["stages"]]
    require(stages and stages == sorted(set(stages)) and 0 < stages[0] < stages[-1] == 100,
            "invalid stages")
    current = stages.index(count(obs["stage"]))
    priority = {}
    for item in plan["slices"]:
        signal = obs["feedback"][item["feedback"]]
        priority[item["id"]] = count(signal["reports"]) * count(signal["severity"])

    def rate(group):
        wins, size = map(count, obs[group])
        require(0 < size and wins <= size, "invalid cohort")
        gate(group, size >= count(policy["min_cohort"]))
        return wins/size

    lift = rate("variant") - rate("control")
    gate("growth", lift >= 0)
    target = plan["target"]
    outcome = count(obs["outcome"])
    gate("customer", outcome >= target if target > plan["baseline"] else outcome <= target)
    costs = obs["costs_cents"]
    require({"ai","infra","support"} <= costs.keys(), "incomplete costs")
    cost = sum(map(count, costs.values()))
    revenue = count(obs["revenue_cents"])
    customers = count(obs["customers"])
    require(customers > 0, "missing customers")
    gate("margin", revenue > 0 and (revenue-cost)*10000 >= count(policy["min_margin_bp"])*revenue)
    return dict(decision="hold" if blocked else "manual-review", blocked=blocked,
                failures=failures, priority=sorted(priority, key=priority.get, reverse=True),
                next_percent=None if blocked or current+1 == len(stages) else stages[current+1],
                lift_points=round(lift*100, 3), cost_per_customer_cents=cost/customers,
                margin_percent=round(100*(revenue-cost)/revenue, 2) if revenue else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("observations", nargs="?", type=Path)
    args = parser.parse_args()
    try:
        def read(path):
            return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)
        plan = read(args.plan)
        report = audit(plan, read(args.observations)) if args.observations else compile_orders(plan)
        print(json.dumps(report, indent=2))
        raise SystemExit(int(isinstance(report, dict) and report["decision"] == "hold"))
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        parser.error(str(exc))
