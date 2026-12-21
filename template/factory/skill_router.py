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


from startup import dashboard, read

# Lead first. Specialist evidence stays mandatory even when its guide is deferred.
LEADS = {"change":"review-and-integrate","bug":"debug-and-regression",
         "landing":"saas-product-ux","product":"venture-product-brief",
         "release":"release-readiness-gate"}
WORKFLOWS = {"requirements":"spec-to-slice","strategy":"decision-validation",
             "backend":"add-or-update-api-endpoint","improvement":"evaluate-agent-change",
             "coordination":"agent-work-coordination","growth":"acquisition-experiment",
             "architecture":"product-architecture"}


def select(order, changed=(), mode=None):
    if mode is None:
        mode = dashboard(read())["mode"]
    if mode not in ("startup","growth"):
        raise ValueError("invalid mode")
    check(order, "ready", None)
    risks = infer(order, changed)
    required = check(dict(order, risks=sorted(risks)), "ready", None)
    kind = order.get("kind", "change")
    if kind not in KINDS:
        raise ValueError("Unknown order kind")
    skills = {x for x in required if not x.startswith("test:")} | set(KINDS[kind])
    if "api" in risks:
        skills.update(["add-or-update-api-endpoint", "backend-service-api-layer"])
    extras = order.get("extra_skills", [])
    if not isinstance(extras,list) or not all(isinstance(x,str) and x in {
            p.parent.name for p in SKILLS.glob("*/SKILL.md")} for x in extras):
        raise ValueError("unknown extra skill")
    if 'workflow' in order and order['workflow'] not in WORKFLOWS:
        raise ValueError('unknown workflow')
    lead = WORKFLOWS[order["workflow"]] if "workflow" in order else LEADS[kind]
    if "workflow" not in order and kind=="change" and "api" in risks:
        lead = WORKFLOWS["backend"]
    skills.update([lead,*extras])
    if not all((SKILLS / key / "SKILL.md").is_file() for key in skills):
        raise ValueError("Missing mandatory skill")
    priority = [lead,"duplicate-payment-prevention","secure-endpoint-authorization",
                "multi-tenant-data-isolation","verify-user-journey",*extras,*sorted(skills)]
    ranked = list(dict.fromkeys(k for k in priority if k in skills))
    cut = 3 if mode=="startup" else 5
    return dict(mode=mode, lead=lead, read_first=ranked[:cut], on_demand=ranked[cut:],
                skills=sorted(skills), required=required, risks=sorted(risks))


if __name__ == "__main__":
    print(json.dumps(select(json.loads(Path(sys.argv[1]).read_text(), object_pairs_hook=unique),
                            sys.argv[2:]), indent=2))
