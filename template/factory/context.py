"""Inspect a product checkout for handoff without modifying its files."""
import argparse
import json
import os
import tempfile
import re
import subprocess
from pathlib import Path


def git(*args, output=None):
    return subprocess.run(
        ["git", "--no-optional-locks", *args],
        stdout=output,
        cwd=Path(__file__).resolve().parents[1],
    ).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Starting commit SHA")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--patch", action="store_true")
    mode.add_argument("--patch-file", action="store_true",
                      help="Save full status and patches outside the product and print a JSON pointer")
    args = parser.parse_args()
    comparisons = []
    if args.base:
        if not re.fullmatch(r"[0-9a-fA-F]{7,64}", args.base):
            parser.error("Supply a commit SHA")
        if git("merge-base", "--is-ancestor", args.base, "HEAD"):
            parser.error("Base missing or divergent. Check branch and fetch history.")
        comparisons.append(("Committed since base", [args.base, "HEAD"]))
    comparisons.extend([("Staged", ["--cached"]), ("Unstaged", [])])
    if not args.patch_file:
        return render(parser, comparisons, args.patch)
    repo = Path(__file__).resolve().parents[1]
    if Path(tempfile.gettempdir()).resolve().is_relative_to(repo):
        parser.error("Choose a temporary directory outside this checkout")
    with tempfile.NamedTemporaryFile(prefix="developer-context-", suffix=".txt", delete=False) as out:
        path = Path(out.name)
        try:
            render(parser, comparisons, True, out)
        except BaseException:
            out.close()
            path.unlink(missing_ok=True)
            raise
    print(json.dumps({"path": str(path), "bytes": path.stat().st_size}, sort_keys=True))


def render(parser, comparisons, patch, output=None):
    if git("status", "--short", "--branch", "--untracked-files=all", output=output):
        parser.error("Cannot read checkout")
    for label, revisions in comparisons:
        if output is None:
            print(label, flush=True)
        else:
            output.write((label + os.linesep).encode())
            output.flush()
        mode = "--patch" if patch else "--stat"
        if git("diff", "--no-ext-diff", "--no-textconv", mode, *revisions, "--", output=output):
            parser.error("Cannot read diff")


if __name__ == "__main__":
    main()
