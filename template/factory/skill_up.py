"""Validate Skill-Up suites by default. Live evaluation needs one named skill."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

import toolkit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"github-source-of-truth", "multi-tenant-data-isolation", "token-efficient-skill-usage"}


REQUIRED.update({
    "recursive-harness-improvement", "controlled-harness-experiment", "cross-project-learning",
    "founder-office-hours", "executive-plan-review", "exploratory-browser-qa", "release-readiness-gate",
    "review-and-integrate", "feedback-to-work-order", "security-threat-model",
    "weekly-factory-improvement", "model-routing-and-budget", "agent-work-coordination",
    "evaluate-agent-change", "ai-security-hardening", "spec-to-slice", "verify-user-journey",
})


def suites(root):
    skills = root / ".agents" / "skills"
    found = {p.parent.parent.name: p.parent.parent for p in skills.glob("*/evals/eval.yaml")}
    missing = REQUIRED - found.keys()
    if missing:
        raise ValueError("Missing evaluation suites: " + ", ".join(sorted(missing)))
    for path in found.values():
        if not (path / "SKILL.md").is_file() or not path.resolve().is_relative_to(skills.resolve()):
            raise ValueError(f"Invalid skill directory: {path}")
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", nargs="?")
    parser.add_argument("--live", action="store_true", help="Start a real Codex run with local credentials")
    args = parser.parse_args()
    available = suites(ROOT)
    if args.skill and args.skill not in available:
        parser.error("Choose from " + ", ".join(sorted(available)))
    if args.live and not args.skill:
        parser.error("Live runs require one skill name")
    if toolkit.CACHE.is_relative_to(ROOT):
        parser.error("Keep tools outside the project")
    toolkit.CACHE.mkdir(parents=True, exist_ok=True)
    binary = toolkit.install("skill-up")
    for name in [args.skill] if args.skill else sorted(available):
        print(f"Checking {name}", flush=True)
        path = available[name]
        subprocess.run([binary, "validate"], cwd=path, check=True)
        subprocess.run([binary, "run", "--dry-run"], cwd=path, check=True)
        if args.live:
            output = tempfile.mkdtemp(prefix=f"skill-up-{name}-", dir=toolkit.CACHE.parent)
            print(f"Private reports: {output}", flush=True)
            subprocess.run([binary, "run", "--output-dir", output, "--format", "junit",
                            "--format", "html"], cwd=path, check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
