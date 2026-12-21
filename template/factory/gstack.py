"""Read-only gstack detection and revision-bound release evidence checks."""
import argparse
import json
from pathlib import Path
import re
import subprocess

import toolkit
from harness_cost import unique


def health():
    pin = toolkit.SOURCES[toolkit.GSTACK]
    locations = [toolkit.CACHE / pin]
    for base in (Path.cwd(), Path.home()):
        for host in (".claude", ".agents", ".codex"):
            locations.append(base / host / "skills" / "gstack")
    found = []
    for path in locations:
        if not (path / "SKILL.md").is_file():
            continue
        revision = None
        if (path / ".git").exists():
            result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=path,
                                    text=True, capture_output=True, timeout=10)
            if result.returncode == 0:
                revision = result.stdout.strip()
        found.append(dict(location=str(path), revision=revision,
                          matches_pin=revision == pin, cache=path == locations[0]))
    return dict(pin=pin, detected=found)


def gate(report, sha, required):
    if not re.fullmatch("[0-9a-f]{40}", sha) or not required:
        raise ValueError("Expected a full candidate SHA and required check names")
    blockers = []
    for key in ("owner", "recovery", "baseline", "stop_threshold", "window"):
        if not isinstance(report.get(key), str) or not report[key].strip():
            blockers.append(key)
    if report.get("sha") != sha:
        blockers.append("candidate")
    if report.get("blockers") != []:
        blockers.append("unresolved blockers")
    checks = report.get("checks", {})
    for name in sorted(set(required) | {"review", "tests"} | set(checks)):
        row = checks.get(name, {})
        if (row.get("sha") != sha or row.get("result") != "pass"
                or not isinstance(row.get("evidence"), str) or not row["evidence"].strip()):
            blockers.append(name)
    return {"decision": "HOLD" if blockers else "READY", "sha": sha, "missing_or_failed": blockers}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="command", required=True)
    actions.add_parser("health")
    check = actions.add_parser("gate")
    check.add_argument("report", type=Path)
    check.add_argument("--sha", required=True)
    check.add_argument("--require", nargs="+", required=True)
    args = parser.parse_args()
    if args.command == "health":
        print(json.dumps(health()))
    else:
        try:
            data = json.loads(args.report.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
            result = gate(data, args.sha, args.require)
        except (ValueError, TypeError, AttributeError, OSError) as error:
            parser.error(f"HOLD: {error}")
        result["scope"] = "local evidence only"
        print(json.dumps(result))
        raise SystemExit(int(result["decision"] != "READY"))
