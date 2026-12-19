"""Fetch a reviewed Harness² snapshot and run its deterministic demo in Docker."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid

import toolkit

REPO = "google-research/harness2"
IMAGE = "python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14"
PROBE = """
import json, sys
from pathlib import Path
from harness2.cli.demo import main

k = int(sys.argv[1])
root = Path("/tmp/trial")
args = ["--output", str(root), "--k", str(k), "--mode", "both"]
if main(args):
    raise SystemExit("demo failed")
result = json.loads((root / "demo.json").read_text())
if result["done"] != 2 or result["failed"]:
    raise SystemExit("incomplete demo")
for task, total in [("ledger-1", "85.15"), ("ledger-2", "20.25")]:
    path = root / "runs" / f"demo-oc-agg{k}" / task / "summary.json"
    selected = json.loads(path.read_text())["selections"]
    for mode in ("agg", "seq"):
        answer = Path(selected[mode]["chosen_run_dir"]) / "answer.txt"
        if answer.read_text().strip() != "Total: " + total:
            raise SystemExit("incorrect signed total")
if main(args):
    raise SystemExit("resume failed")
resume = json.loads((root / "demo.json").read_text())
if resume["execution_count"] or resume["editor_calls"]:
    raise SystemExit("repeated completed work")
print(json.dumps(dict(tasks=2, modes=["parallel","sequential"], k=k,
                      executions=result["execution_count"], resumed_executions=0)))
"""


def command(source, name, k):
    if k not in (1, 2):
        raise ValueError("Choose k=1 or 2")
    return ["docker", "run", "--rm", "--name", name, "--network=none", "--read-only",
            "--user=65534:65534", "--cap-drop=ALL", "--security-opt=no-new-privileges",
            "--cpus=1", "--pids-limit=64", "--memory=512m", "--tmpfs=/tmp:rw,size=128m",
            "--env=HOME=/tmp", "--mount", f"type=bind,src={source},dst=/src/harness2,readonly",
            "--workdir=/src", IMAGE, "python", "-B", "-c", PROBE, str(k)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("health", "fetch", "demo"))
    parser.add_argument("--k", type=int, choices=(1, 2), default=1)
    args = parser.parse_args()
    pin = toolkit.SOURCES[REPO]
    cached = (toolkit.CACHE / pin / "harness2/cli/demo.py").is_file()
    if args.action == "health":
        print(json.dumps(dict(pin=pin, cached=cached, docker_cli=bool(shutil.which("docker")),
                              installed_demo=bool(shutil.which("harness2-demo")))))
        return
    if toolkit.CACHE.is_relative_to(toolkit.HERE.parent):
        parser.error("Use an external tools cache")
    toolkit.CACHE.mkdir(parents=True, exist_ok=True)
    root = toolkit.source(REPO)
    if not (root / "harness2/cli/demo.py").is_file():
        parser.error("Missing demo entry point")
    if args.action == "fetch":
        print(pin)
        return
    if not shutil.which("docker"):
        parser.error("Docker required for isolated execution")
    with tempfile.TemporaryDirectory() as tmp:
        # Export only tracked package files. Exclude Git metadata and host configuration.
        subprocess.run(["git", "checkout-index", "--all", "--prefix=" + Path(tmp).as_posix() + "/"],
                       cwd=root, check=True, timeout=30)
        source = Path(tmp) / "harness2"
        if source.is_symlink() or any(p.is_symlink() for p in source.rglob("*")):
            parser.error("Unexpected package symlink")
        name = "devos-h2-" + uuid.uuid4().hex
        try:
            subprocess.run(command(source, name, args.k), check=True, timeout=180)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", name], timeout=15, check=False)
            raise


if __name__ == "__main__":
    main()
