"""Fail closed on missing measurements. No deployment or merge actions."""
import argparse
import json
from pathlib import Path

from harness_cost import unique

MINIMUM = dict(coverage=90, performance=90, accessibility=95, required_checks=100,
               critical_journeys=100, recovery=100, token_reduction=20)
ZERO = ("critical_findings", "tenant_failures", "serious_accessibility", "unauthorized_merges")


def assess(data):
    failed, missing = [], []
    for name in [*MINIMUM, *ZERO, "quality_preserved"]:
        value = data.get(name)
        if value is None:
            missing.append(name)
        elif name == "quality_preserved":
            if value is not True:
                failed.append(name)
        elif type(value) not in (int,float) or not (
                value == 0 if name in ZERO else MINIMUM[name] <= value <= 100):
            failed.append(name)
    return dict(decision="HOLD" if failed or missing else "manual-review",
                failed=failed, missing=missing)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    result = assess(json.loads(cli.parse_args().file.read_text(), object_pairs_hook=unique))
    print(json.dumps(result))
    raise SystemExit(int(result["decision"] == "HOLD"))
