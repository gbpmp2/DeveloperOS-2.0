"""Route by approved order plus path hints. Always retain mandatory policy and tests."""
import json
from pathlib import Path
import sys

SKILLS = Path(__file__).resolve().parents[1] / ".agents/skills"
sys.path.insert(0, str(SKILLS / "skill-policy-engine"))
from check import check, unique, infer

KINDS = {
    "change": [],
    "bug": ["debug-and-regression"],
    "landing": ["conversion-optimization", "saas-product-ux", "verify-user-journey"],
    "product": ["venture-product-brief", "product-architecture", "select-product-stack"],
    "release": ["release-readiness-gate", "release-and-recover", "security-threat-model"],
}


def select(order, changed=()):
    check(order, "ready", None)
    risks = infer(order, changed)
    required = check(dict(order, risks=sorted(risks)), "ready", None)
    kind = order.get("kind", "change")
    if kind not in KINDS:
        raise ValueError("Unknown order kind")
    skills = {x for x in required if not x.startswith("test:")} | set(KINDS[kind])
    if "api" in risks:
        skills.update(["add-or-update-api-endpoint", "backend-service-api-layer"])
    if not all((SKILLS / key / "SKILL.md").is_file() for key in skills):
        raise ValueError("Missing mandatory skill")
    return dict(skills=sorted(skills), required=required, risks=sorted(risks))


if __name__ == "__main__":
    print(json.dumps(select(json.loads(Path(sys.argv[1]).read_text(), object_pairs_hook=unique),
                            sys.argv[2:]), indent=2))
