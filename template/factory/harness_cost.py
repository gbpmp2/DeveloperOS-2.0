"""Compare matched, content-free usage exports. All prices are nanos per token."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path

from evidence import count, require, text

BILLING = {"uncached", "cached", "output"}


def ratio(n, d):
    return n / d if d else None


def summarize(rows, rates):
    totals, tokens, agents = Counter(), Counter(), Counter()
    costs, tools = defaultdict(Counter), defaultdict(Counter)
    seen, accepted, requests = set(), set(), set()
    require(isinstance(rows, list) and rows, "missing tasks")
    for row in rows:
        key = text(row, "task"), text(row, "fixture")
        require(key not in seen, "duplicate task")
        seen.add(key)
        text(row, "evidence")
        require(type(row["accepted"]) is bool, "invalid acceptance")
        if row["accepted"]:
            accepted.add(key)
        totals["regressions"] += count(row, "regressions")
        totals["latency_ms"] += count(row, "latency_ms")
        calls = row["requests"]
        require(isinstance(calls, list) and calls, "missing requests")
        used = set()
        for req in calls:
            rid = text(req, "id")
            require(rid not in requests, "duplicate request")
            requests.add(rid)
            prices = rates[text(req, "model")]
            require(set(prices) == BILLING, "unsupported rates")
            agent = text(req, "agent")
            usage = req["usage"]
            require(isinstance(usage, dict) and usage, "missing usage")
            bill = Counter()
            for source, split in usage.items():
                require(source.strip() and isinstance(split, dict) and set(split) == BILLING,
                        "supply non-overlapping counts by billing type")
                for kind in BILLING:
                    n = count(split, kind)
                    price = n * count(prices, kind)
                    tokens[kind] += n
                    bill[kind] += n
                    costs[source][kind] += price
                    agents[agent] += price
            require(sum(bill.values()) > 0, "empty request")
            static = count(req, "static_input")
            require(static <= bill["cached"] + bill["uncached"], "invalid static count")
            totals["static_input"] += static
            require(isinstance(req["tools"], list), "expected tool results")
            for tool in req["tools"]:
                name = text(tool, "name")
                require(type(tool["ok"]) is bool, "invalid tool result")
                tools[name]["calls"] += 1
                tools[name]["errors"] += int(not tool["ok"])
                used.add(name)
        for name in used:
            tools[name]["tasks"] += 1
    spend = sum(agents.values())
    size = len(seen)
    inputs = tokens["cached"] + tokens["uncached"]
    return seen, accepted, dict(
        tasks=size, accepted=len(accepted), cost_nanos=spend,
        nanos_per_accepted=ratio(spend, len(accepted)), tokens=tokens,
        source_nanos=costs, agent_nanos=agents, regressions=totals["regressions"],
        cached_input_share=ratio(tokens["cached"], inputs),
        static_per_request=totals["static_input"] / len(requests),
        requests_per_task=len(requests) / size, latency_ms_per_task=totals["latency_ms"] / size,
        tools={k: dict(task_share=v["tasks"]/size, error_rate=v["errors"]/v["calls"],
                       errors=v["errors"], calls=v["calls"]) for k, v in tools.items()})


def compare(data):
    currency = text(data, "currency")
    text(data, "rate_source")
    cases, passed, b = summarize(data["baseline"], data["rates"])
    other, kept, c = summarize(data["candidate"], data["rates"])
    require(cases == other, "unmatched fixtures")
    hold = []
    if not passed or not kept:
        hold.append("missing accepted work")
    elif Fraction(c["cost_nanos"], len(kept)) >= Fraction(b["cost_nanos"], len(passed)):
        hold.append("no cost improvement")
    if passed - kept or c["regressions"]:
        hold.append("quality regression")
    for key in ("requests_per_task", "latency_ms_per_task"):
        if c[key] > b[key]:
            hold.append(key)
    if b["cached_input_share"] is not None and (
            c["cached_input_share"] is None or c["cached_input_share"] < b["cached_input_share"]):
        hold.append("lower cached input share")
    for name, tool in c["tools"].items():
        prior = b["tools"].get(name, {})
        if any(tool[k] > prior.get(k, 0) for k in ("errors", "error_rate")):
            hold.append("tool errors: " + name)
    return dict(currency=currency, baseline=b, candidate=c, hold=hold,
                next="investigate" if hold else "manual review")


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate field")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        report = compare(json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, sort_keys=True, indent=2))
    if report["hold"]:
        raise SystemExit(1)
