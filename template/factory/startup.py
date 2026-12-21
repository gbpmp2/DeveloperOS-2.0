"""Offline stage, customer and matched trial reports. No grants or external calls."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT/"factory/startup.json"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def amount(n):
    require(type(n) is int and n >= 0, "expected unsigned integer")
    return n


def totals(rows):
    accepted = tokens = known = missing = 0
    for row in rows:
        require(type(row["accepted"]) is bool, "invalid outcome")
        accepted += row["accepted"]
        tokens += amount(row["tokens"])
        if row["micros"] is None:
            missing += 1
        else:
            known += amount(row["micros"])
    return dict(attempted=len(rows), accepted=accepted, tokens=tokens,
                known_micros=known, unpriced=missing,
                tokens_per_accept=tokens/accepted if accepted else None,
                micros_per_accept=known/accepted if accepted and not missing else None)


def dashboard(data):
    customers, paid, interviews = map(amount,(data["customers"],data["paid"],data["interviews"]))
    require(paid <= customers, "paid customers exceed total")
    require(re.fullmatch("[A-Z]{3}", data["currency"]), "currency")
    started = date.fromisoformat(data["started"]) if data["started"] is not None else None
    sale = date.fromisoformat(data["first_sale"]) if data["first_sale"] is not None else None
    require(not sale or (started and sale >= started), "invalid sale date")
    require(not paid or sale, "missing first sale")
    policy = data["growth"]
    require(min(amount(policy["customers"]),amount(policy["paid"])) > 0, "growth threshold")
    eligible = customers >= policy["customers"] and paid >= policy["paid"]
    mode = data["mode"]
    require(mode in ("startup","growth","auto"), "unknown mode")
    if mode == "auto":
        mode = "growth" if eligible else "startup"
    rows = data["features"]
    ids = [r["id"] for r in rows]
    require(len(set(ids))==len(ids) and all(type(i) is str and i.strip() for i in ids),
            "invalid feature IDs")
    return dict(mode=mode, writers=1 if mode=="startup" else 2, eligible=eligible,
                customers=customers, paid=paid, interviews=interviews,
                paid_percent=round(100*paid/customers,2) if customers else None,
                days_to_first_sale=(sale-started).days if sale else None,
                currency=data["currency"], **totals(rows))


def compare(rows):
    require(bool(rows), "empty experiment")
    arms = {k:{} for k in ("off","brief","full")}
    skill = rows[0]["skill"]
    currency = rows[0]["currency"]
    require(skill in {p.parent.name for p in (ROOT/".agents/skills").glob("*/SKILL.md")},
            "unknown skill")
    require(re.fullmatch("[A-Z]{3}",currency), "currency")
    for row in rows:
        arm = row["arm"]
        key = (row["task"],row["model"],amount(row["seed"]))
        require(all(type(k) is str and k.strip() for k in key[:2]), "missing trial identity")
        require(row["skill"]==skill and row["currency"]==currency, "mixed experiment")
        require(arm in arms and key not in arms[arm], "duplicate or unknown arm")
        require(type(row["checks"]) is bool and type(row["accepted"]) is bool, "invalid outcome")
        arms[arm][key] = dict(row, accepted=row["accepted"] and row["checks"])
    require(all(set(v)==set(arms["off"]) for v in arms.values()), "unmatched trials")
    return {k:totals(v.values()) for k,v in arms.items()}


def read(path=PROFILE):
    def unique(pairs):
        require(len(dict(pairs))==len(pairs), "duplicate JSON field")
        return dict(pairs)
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("report", choices=["dashboard","compare"])
    parser.add_argument("file", type=Path, nargs="?")
    args = parser.parse_args()
    if args.report=="compare" and not args.file:
        parser.error("supply matched observations")
    print(json.dumps((dashboard if args.report=="dashboard" else compare)(read(args.file or PROFILE)),indent=2))
