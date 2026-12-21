"""Score matched exports and emit a content-free experiment record."""
import argparse
import hashlib
import json
from pathlib import Path

from harness_cost import compare, unique

CHANGES = ("context", "routing", "verification", "skill-retirement", "planning")


def score(data, change, budget):
    if change not in CHANGES or type(budget) is not int or budget <= 0:
        raise ValueError("Provide an allowed change and positive total budget in nanos")
    report = compare(data)
    hold = report["hold"]
    baseline, candidate = report["baseline"], report["candidate"]
    if baseline["cost_nanos"] + candidate["cost_nanos"] > budget:
        hold.append("experiment over budget")
    if candidate["accepted"] != candidate["tasks"]:
        hold.append("unaccepted candidate tasks")
    if not candidate["cost_nanos"] or not baseline["cost_nanos"]:
        hold.append("unpriced work")
    identity = [change, data.get("variant", "default"), data.get("seed", 0),
                sorted((row["task"], row["fixture"]) for row in data["baseline"]),
                [sorted({req["model"] for row in data[arm] for req in row["requests"]})
                 for arm in ("baseline", "candidate")]]
    fingerprint = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    # Never export task names, model identifiers, tool errors, prompts or links.
    return dict(experiment=fingerprint, change=change, tasks=candidate["tasks"],
                accepted=candidate["accepted"], regressions=candidate["regressions"],
                baseline_nanos=baseline["cost_nanos"], candidate_nanos=candidate["cost_nanos"],
                decision="hold" if hold else "manual-review"), hold


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--change", required=True, choices=CHANGES)
    parser.add_argument("--budget-nanos", required=True, type=int)
    parser.add_argument("--memory", type=Path, help="Private directory for one record per experiment")
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        record, reasons = score(data, args.change, args.budget_nanos)
        if args.memory:
            args.memory.mkdir(parents=True, exist_ok=True)
            path = args.memory / (record["experiment"] + ".json")
            with path.open("x", encoding="utf-8") as stream:
                json.dump(record, stream, sort_keys=True)
    except FileExistsError:
        parser.error("Already recorded. Review the existing decision.")
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(record))
    if reasons:
        raise SystemExit("HOLD: " + ", ".join(reasons))
