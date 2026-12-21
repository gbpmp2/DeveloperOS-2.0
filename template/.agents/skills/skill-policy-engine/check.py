"""Validate a single order. No shell, network, or execution of record content."""
import argparse
import json
import sys
from pathlib import Path, PurePosixPath

POLICY = {
    "general": "review-and-integrate",
    "api": "secure-endpoint-authorization",
    "tenant": "multi-tenant-data-isolation",
    "ui": "verify-user-journey",
    "migration": "release-and-recover",
    "billing": "duplicate-payment-prevention",
    "auth": "security-threat-model",
    "infra": "reproducible-environments",
    "runtime": "cloud-worker-lifecycle",
    "architecture": "architecture-drift-detection",
    "discovery": "venture-product-brief",
    "fit": "product-market-fit-evaluation",
    "acquisition": "acquisition-experiment",
    "conversion": "conversion-optimization",
    "analytics": "product-analytics-and-experimentation",
    "portfolio": "venture-portfolio-governance",
    "benchmark": "evaluate-agent-change",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate field {key}")
        result[key] = value
    return result


def writer_scope(order):
    require(text(order.get("id")) and text(order.get("owner")), "missing writer identity")
    scope = order.get("scope")
    require(isinstance(scope, list) and scope and all(map(text, scope)), "scope")
    result = []
    for item in scope:
        path = PurePosixPath(item.casefold())
        if (path.is_absolute() or not path.parts or any(p.endswith((" ", ".")) for p in path.parts)
                or any(c in item for c in "\\:*?[]")):
            raise ValueError("Expected explicit repository-relative paths")
        result.append(path)
    return result


HINTS = {
    "api": {"api", "routes", "endpoints", "webhooks"},
    "auth": {"auth", "oauth", "sessions", "login"},
    "billing": {"billing", "payments", "stripe", "payment", "refund", "refunds", "checkout", "invoice", "invoices"},
    "tenant": {"tenant", "tenants", "workspace", "workspaces", "db", "sql", "migrations"},
    "migration": {"migrations", "migration"},
    "ui": {"ui", "frontend", "tsx", "jsx", "css", "html"},
    "infra": {"terraform", "dockerfile", "workflows"},
}


def infer(order, changed=()):
    import re
    words = set(re.split("[^a-z0-9]+", " ".join([*order["scope"], *changed]).lower()))
    risks = set(order["risks"]) | {r for r, keys in HINTS.items() if keys & words}
    if order.get("kind") == "landing":
        risks.update(("conversion", "ui"))
    if order.get("kind") == "release":
        risks.update(("auth", "migration"))
    if order.get("kind") == "product":
        risks.update(("architecture", "discovery"))
    if 'billing' in risks:
        risks.update(('auth','tenant'))
    if "api" in risks:
        risks.add("tenant")
    return risks


def check(order, mode, sha):
    require(isinstance(order, dict), "expected order object")
    writer_scope(order)
    for key in "requirement blueprint excluded rollback".split():
        require(text(order.get(key)), f"missing {key}")
    risks = order.get("risks")
    require(isinstance(risks, list) and risks and all(map(text, risks)), "risks")
    deps = order.get("dependencies")
    require(isinstance(deps, dict) and order["id"] not in deps and
            all(text(k) and v == "verified" for k, v in deps.items()), "blocked dependency")
    for key in ("criteria", "checks"):
        items = order.get(key)
        require(isinstance(items, dict) and items and
                all(text(k) and text(v) for k, v in items.items()), key)
    require(order["criteria"].keys() == order["checks"].keys(), "criterion mismatch")
    risks = infer(order) | {"general"}
    require(risks <= POLICY.keys(), "unknown risk")
    required = {"test:" + k for k in order["criteria"]} | {POLICY[r] for r in risks}
    if order.get("kind") == "release":
        required.add("release-readiness-gate")
    if "ui" in risks:
        required.add("saas-product-ux")
    if "benchmark" in risks:
        required.add("token-efficient-skill-usage")
    for risk, tests in {"billing":["financial-boundary","replay"],
                        "tenant":["tenant-denial"], "api":["authorization"],
                        "auth":["authorization"], "ui":["browser"]}.items():
        if risk in risks:
            required.update("test:"+name for name in tests)
    if mode == "verify":
        import re
        require(re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", sha or ""), "full SHA required")
        evidence = order.get("evidence")
        require(isinstance(evidence, dict) and required <= evidence.keys(), "missing evidence")
        for key, item in evidence.items():
            require(isinstance(item, dict) and item.get("sha") == sha and
                    item.get("status") == "pass" and text(item.get("link")), f"invalid evidence {key}")
    return sorted(required)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["ready", "verify"])
    parser.add_argument("order", type=Path)
    parser.add_argument('--changed', nargs='*', default=[])
    parser.add_argument('--sha')
    args = parser.parse_args()
    try:
        data = json.loads(args.order.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        if args.changed:
            check(data, 'ready', None)
            data['risks'] = sorted(infer(data, args.changed))
        print(json.dumps({"required": check(data, args.mode, args.sha)}))
    except (ValueError, OSError) as error:
        sys.exit(f"Blocked: {error}")
