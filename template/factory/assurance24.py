"""Read trusted review evidence and actual expense receipts offline."""
import json
from pathlib import Path
import re
import sys


def minor_units(value, currency):
    digits = {"USD":2, "EUR":2, "JPY":0, "KWD":3}[currency]
    if not isinstance(value,str) or not re.fullmatch(r"-?[0-9]{1,15}(?:\.[0-9]+)?",value):
        raise ValueError("decimal string required")
    whole, _, fraction = value.lstrip("-").partition(".")
    if len(fraction) > digits:
        raise ValueError("rounding policy required")
    return (-1 if value.startswith("-") else 1)*int(whole + fraction.ljust(digits,"0"))


def review(record):
    sha = record["sha"]
    if not re.fullmatch("[a-f0-9]{40}",sha):
        raise ValueError("revision")
    reviewers = record["reviews"]
    identities = [record["author_digest"]] + [r["digest"] for r in reviewers]
    if not all(re.fullmatch("[a-f0-9]{64}",d) for d in identities):
        raise ValueError("model digest")
    independent = len(set(identities)) == len(identities) and bool(reviewers)
    clean = all(r["sha"] == sha and r["decision"] == "pass" and
                isinstance(r["evidence"],str) and r["evidence"].strip() for r in reviewers)
    costs = dict.fromkeys(["model","repair","ci","infrastructure","labor"],0)
    seen, covered = set(), set()
    for row in record["receipts"]:
        ref, amount, kind = row["id"], row["micros"], row["kind"]
        if (not isinstance(ref,str) or not ref.strip() or ref in seen or kind not in costs
                or row["currency"] != record["currency"] or type(amount) is not int or amount < 0):
            raise ValueError("invalid or duplicate receipt")
        seen.add(ref)
        covered.add(kind)
        costs[kind] += amount
    accepted = record["accepted"]
    if type(accepted) is not int or accepted < 0 or not re.fullmatch("[A-Z]{3}",record["currency"]):
        raise ValueError("invalid count or currency")
    missing = sorted(costs.keys()-covered)
    ready = independent and clean and record["tests_sha"] == sha and record["passed"] is True
    total = sum(costs.values())
    return dict(decision="manual-review" if ready and not missing and accepted else "hold",
                missing=missing, currency=record["currency"], known_micros=total,
                by_kind={k:costs[k] for k in covered},
                micros_per_accepted=total/accepted if accepted and not missing else None)


if __name__ == "__main__":
    result = review(json.loads(Path(sys.argv[1]).read_text()))
    print(json.dumps(result,sort_keys=True))
    sys.exit(int(result["decision"] == "hold"))
