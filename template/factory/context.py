"""Inspect a product checkout for handoff without modifying its files."""
import argparse
import re
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.run(
        ["git", "--no-optional-locks", *args],
        cwd=Path(__file__).resolve().parents[1],
    ).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Starting commit SHA")
    parser.add_argument("--patch", action="store_true")
    args = parser.parse_args()
    if git("status", "--short", "--branch", "--untracked-files=all"):
        parser.error("Cannot read checkout")
    comparisons = []
    if args.base:
        if not re.fullmatch(r"[0-9a-fA-F]{7,64}", args.base):
            parser.error("Supply a commit SHA")
        if git("merge-base", "--is-ancestor", args.base, "HEAD"):
            parser.error("Base missing or divergent. Check branch and fetch history.")
        comparisons.append(("Committed since base", [args.base, "HEAD"]))
    comparisons.extend([("Staged", ["--cached"]), ("Unstaged", [])])
    for label, revisions in comparisons:
        print(label, flush=True)
        mode = "--patch" if args.patch else "--stat"
        if git("diff", "--no-ext-diff", "--no-textconv", mode, *revisions, "--"):
            parser.error("Cannot read diff")


if __name__ == "__main__":
    main()
