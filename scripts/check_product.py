"""Validate a freshly generated DeveloperOS product against its source template."""
import json
from pathlib import Path
import re
import sys

SOURCE = Path(__file__).resolve().parents[1] / "template"


def check(root):
    for source in SOURCE.rglob("*"):
        if source.is_file() and not (root / source.relative_to(SOURCE)).is_file():
            raise SystemExit(f"Missing generated file: {source.relative_to(SOURCE)}")

    skills = root / ".agents/skills"
    catalog = (skills / "README.md").read_text(encoding="utf-8")
    names = {item.name for item in skills.iterdir() if item.is_dir()}
    if not names:
        raise SystemExit("Empty skill library")
    for name in sorted(names):
        path = skills / name / "SKILL.md"
        if not path.is_file() or f"]({name}/SKILL.md)" not in catalog:
            raise SystemExit(f"Missing skill or catalog link: {name}")
        parts = path.read_text(encoding="utf-8-sig").split("---", 2)
        if len(parts) != 3 or parts[0].strip() or not parts[2].strip():
            raise SystemExit(f"Missing front matter or instructions: {name}")
        fields = parts[1].splitlines()
        if f"name: {name}" not in fields or not any(
            re.match(r"^description:\s*\S", line) for line in fields
        ):
            raise SystemExit(f"Invalid skill metadata: {name}")

    for path in root.rglob("*.md"):
        body = path.read_text(encoding="utf-8-sig")
        if "{{PRODUCT_NAME}}" in body:
            raise SystemExit(f"Unresolved product name: {path}")
        for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", body):
            if re.match(r"^[a-zA-Z][\w+.-]*:", link):
                continue
            target = (path.parent / link).resolve()
            if not target.is_relative_to(root) or not target.exists():
                raise SystemExit(f"Broken local link in {path}: {link}")

    for path in root.rglob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if path == skills / "evaluate-agent-change/evals/routing.json":
            for case in data:
                missing = {case["lead"], *case["support"]} - names
                if missing:
                    raise SystemExit(f"Unknown routing targets: {sorted(missing)}")
    print(f"Verified generated files, {len(names)} skills, links and routing targets")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
