"""Resolve one capability without loading unrelated skill bodies or starting tools."""
import argparse
import json
from pathlib import Path
from toolkit import GUIDES

ROOT = Path(__file__).resolve().parents[1]
# Local workflow, verification entry point, selected external guidance.
ROUTES = {
    "token-cost-benchmark": ("token-efficient-skill-usage", "factory/evidence.py", []),
    "agent-runtime-security": ("cloud-worker-lifecycle", "factory/security.sh", ["differential-review"]),
    "architecture-fitness-tests": ("architecture-drift-detection", "factory/quality/boundaries.cjs",
                                   ["domain-modeling", "improve-codebase-architecture"]),
    "visual-regression-verification": ("verify-user-journey", "factory/quality.sh", ["web-design-guidelines"]),
    "design-system-enforcement": ("saas-product-ux", "factory/quality/journeys.spec.mjs",
                                  ["frontend-design", "impeccable", "design-taste-frontend"]),
    "customer-discovery-validation": ("venture-product-brief", "factory/evidence.py",
                                      ["interview-script", "customer-research", "prioritize-assumptions"]),
    "product-market-fit-evaluation": ("product-market-fit-evaluation", "factory/evidence.py", ["pricing"]),
    "conversion-optimization": ("conversion-optimization", "factory/scorecard.py", ["cro", "signup", "onboarding"]),
    "customer-acquisition-engine": ("acquisition-experiment", "factory/scorecard.py",
                                    ["seo-audit", "free-tools", "referrals", "sales-enablement"]),
    "product-analytics-and-experimentation": ("product-analytics-and-experimentation", "factory/analytics.mjs",
                                              ["analytics", "conversion-tracking", "ab-testing"]),
    "agent-quality-benchmark": ("evaluate-agent-change", "factory/evidence.py", ["code-review", "retro"]),
    "venture-portfolio-governance": ("venture-portfolio-governance", "factory/evidence.py", []),
}


def resolve(name):
    skill, check, guides = ROUTES[name]
    workflow = f".agents/skills/{skill}/SKILL.md"
    for path in (workflow, check):
        if not (ROOT / path).is_file():
            raise ValueError(f"{name} missing {path}")
    if set(guides) - GUIDES.keys():
        raise ValueError(f"{name} references an unregistered guide")
    return dict(capability=name, workflow=workflow, verification=check, guides=guides)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=sorted(ROUTES), nargs="?")
    args = parser.parse_args()
    if args.name:
        print(json.dumps(resolve(args.name), indent=2))
    else:
        for key in ROUTES:
            print(key, resolve(key)["workflow"])
