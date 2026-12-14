"""Local decision support for matched agent trials and venture evidence. No writes."""
import argparse
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def count(row, key, minimum=0):
    n = row[key]
    require(type(n) is int and n >= minimum, key)
    return n


def text(row, key):
    value = row[key]
    require(isinstance(value, str) and value.strip(), key)
    return value.strip()


def benchmark(data):
    """Each case includes every attempt, reviewer run and retry for one variant."""
    results, matched = {}, {}
    for side in ("baseline", "candidate"):
        runs = data[side]
        require(isinstance(runs, list) and runs, "missing trials")
        totals = dict(tokens=0, cost_micros=0, retries=0, regressions=0)
        accepted = set()
        cases = set()
        for run in runs:
            case = (text(run, "task"), text(run, "fixture"))
            require(case not in cases, "duplicate trial")
            cases.add(case)
            text(run, "evidence")
            require(type(run["accepted"]) is bool, "accepted")
            if run["accepted"]:
                accepted.add(case)
            totals["retries"] += count(run, "attempts", 1) - 1
            for key in ("tokens", "cost_micros", "regressions"):
                totals[key] += count(run, key)
        matched[side] = cases, accepted
        results[side] = dict(totals, accepted=len(accepted), trials=len(cases),
            tokens_per_accepted=totals["tokens"] / len(accepted) if accepted else None,
            micros_per_accepted=totals["cost_micros"] / len(accepted) if accepted else None)
    b, c = results["baseline"], results["candidate"]
    require(matched["baseline"][0] == matched["candidate"][0], "unmatched fixtures")
    hold = []
    if not b["accepted"] or not c["accepted"]:
        hold.append("missing accepted work")
    if matched["baseline"][1] - matched["candidate"][1] or c["regressions"]:
        hold.append("quality regression")
    if b["accepted"] and c["accepted"]:
        for key in ("tokens_per_accepted", "micros_per_accepted"):
            if c[key] > b[key]:
                hold.append(key)
    return dict(results, hold=hold, next="investigate" if hold else "manual review")


def portfolio(data):
    """One owner-defined cohort and threshold set per venture. Never pool customer counts."""
    limit = count(data, "budget_cents")
    currency = text(data, "currency")
    period = text(data, "period")
    ventures, total = {}, 0
    require(isinstance(data["ventures"], list) and data["ventures"], "empty portfolio")
    for row in data["ventures"]:
        name = text(row, "product")
        require(name.casefold() not in ventures, "duplicate venture")
        owner = text(row, "owner")
        evidence = text(row, "evidence")
        for field in ("buyer", "pain", "alternative", "switch_reason", "channel", "offer",
                      "first_100", "smallest_pilot", "stop_rule", "window"):
            text(row, field)
        spend = count(row, "spent_cents")
        total += spend
        paid = count(row, "paid")
        retained = count(row, "retained")
        require(retained <= paid, "retained exceeds paid")
        minimum = count(row, "min_paid", 1)
        threshold = count(row, "min_retention_percent", 1)
        require(threshold <= 100, "invalid retention target")
        require(type(row["window_complete"]) is bool, "window_complete")
        hold = []
        if not row["window_complete"] or paid < minimum:
            hold.append("insufficient mature demand evidence")
        elif retained * 100 < paid * threshold:
            hold.append("retention below target")
        if spend > count(row, "cap_cents"):
            hold.append("venture cap exceeded")
        if count(row, "security_open"):
            hold.append("security review required")
        ventures[name.casefold()] = dict(product=name, owner=owner, evidence=evidence, hold=hold,
                                          retained_share=retained / paid if paid else None,
                                          remaining_cents=row["cap_cents"] - spend)
    over = total > limit
    return dict(currency=currency, period=period, ventures=list(ventures.values()),
                remaining_cents=limit-total, budget_exceeded=over,
                next="hold" if over or any(v["hold"] for v in ventures.values()) else "manual review")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["benchmark", "portfolio"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8-sig"))
        result = {"benchmark": benchmark, "portfolio": portfolio}[args.mode](data)
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    if result["next"] != "manual review":
        raise SystemExit(1)
