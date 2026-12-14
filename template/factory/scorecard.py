"""Compute per-venture metrics from non-identifying, mature cohort totals."""
import argparse
import json
from pathlib import Path

COUNTS = ("attempts accepted clean_accepts tokens cost_cents escaped_regressions "
          "lead_minutes releases failed_releases recovery_minutes security_open boundary_violations "
          "visual_regressions visitors clicks signups activated paid retained acquisition_cents").split()


def ratio(a, b):
    return round(a / b, 5) if b else None


def score(row):
    if not all(isinstance(row.get(k), str) and row[k].strip()
               for k in ("product", "period", "variant", "evidence", "cohort")):
        raise ValueError("Missing venture, period, variant, cohort definition or evidence reference")
    for k in COUNTS:
        if type(row.get(k)) is not int or row[k] < 0:
            raise ValueError("Missing or invalid count " + k)
    for chain in ("attempts accepted clean_accepts", "releases failed_releases",
                  "visitors clicks signups activated paid retained"):
        keys = chain.split()
        if any(row[x] < row[y] for x, y in zip(keys, keys[1:])):
            raise ValueError("Inconsistent cohort " + chain)
    pairs = {
        "cost_cents_per_accepted_feature": ("cost_cents", "accepted"),
        "tokens_per_accepted_feature": ("tokens", "accepted"),
        "acceptance_rate": ("accepted", "attempts"),
        "without_rework": ("clean_accepts", "accepted"),
        "minutes_to_verified_pr": ("lead_minutes", "accepted"),
        "regressions_per_feature": ("escaped_regressions", "accepted"),
        "release_failure_rate": ("failed_releases", "releases"),
        "minutes_to_recover": ("recovery_minutes", "failed_releases"),
        "click_through": ("clicks", "visitors"),
        "activation": ("activated", "signups"),
        "trial_to_paid": ("paid", "signups"),
        "paid_retention": ("retained", "paid"),
        "acquisition_cost_cents": ("acquisition_cents", "paid"),
    }
    result = {k: row[k] for k in ("product", "period", "variant", "cohort", "evidence",
                                  "security_open", "boundary_violations", "visual_regressions")}
    result.update({key: ratio(row[a], row[b]) for key, (a, b) in pairs.items()})
    return result


def compare(control, candidate):
    for field in ("product", "period", "cohort"):
        if control[field] != candidate[field]:
            raise ValueError("Use matching cohorts")
    if control["variant"] == candidate["variant"]:
        raise ValueError("Use different variants")
    base, new = score(control), score(candidate)
    reasons = []
    for k in ("security_open", "boundary_violations", "visual_regressions"):
        if new[k]:
            reasons.append(k)
    for k in ("acceptance_rate", "without_rework", "activation", "trial_to_paid", "paid_retention"):
        if None in (base[k], new[k]) or new[k] < base[k]:
            reasons.append(k)
    for k in ("regressions_per_feature", "release_failure_rate", "cost_cents_per_accepted_feature"):
        if None in (base[k], new[k]) or new[k] > base[k]:
            reasons.append(k)
    return {"baseline": base, "candidate": new, "hold": reasons,
            "next": "investigate" if reasons else "manual evidence review"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    rows = json.loads(args.file.read_text(encoding="utf-8"))
    if not rows:
        parser.error("No evidence")
    if args.compare and len(rows) != 2:
        parser.error("Supply exactly two variants")
    print(json.dumps(compare(*rows) if args.compare else [score(r) for r in rows], indent=2))
