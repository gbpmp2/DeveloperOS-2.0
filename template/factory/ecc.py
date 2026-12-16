"""Selective ECC references and local configuration checks. No agent execution."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

import toolkit
from harness_cost import unique

ROOT = Path(__file__).resolve().parents[1]
ROLES = "architect planner tdd-guide security-reviewer database-reviewer a11y-architect performance-optimizer build-error-resolver code-reviewer refactor-cleaner doc-updater e2e-runner".split()
PACKS = ["common", "typescript", "react", "react-native", "python", "golang", "rust", "web"]
CONFIG = [".mcp.json", ".claude/settings.json", ".claude/settings.local.json",
          ".codex/config.toml", ".codex/hooks.json", ".cursor/mcp.json", ".vscode/mcp.json",
          ".gemini/settings.json", ".claude/mcp.json"]
LOCK = "factory/agent-config.json"


def scan(root, staged=False):
    def read(name):
        if staged:
            entry = subprocess.check_output(["git", "ls-files", "--stage", "--", name], cwd=root)
            if not entry:
                return None
            if not entry.startswith(b"100") or len(entry.splitlines()) != 1:
                raise ValueError("Invalid staged entry")
            return subprocess.check_output(["git", "show", ":" + name], cwd=root)
        path = root / name
        if not path.resolve().is_relative_to(root) or path.is_symlink():
            raise ValueError("External config link")
        return path.read_bytes() if path.exists() else None

    pins = json.loads(read(LOCK) or b"{}", object_pairs_hook=unique)
    hashes, errors = {}, []
    for name in CONFIG:
        raw = read(name)
        if raw is None:
            continue
        hashes[name] = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        content = raw.decode("utf-8-sig")
        data = tomllib.loads(content) if name.endswith(".toml") else json.loads(content, object_pairs_hook=unique)
        if not isinstance(data, dict):
            raise ValueError("Expected configuration object")
        if re.search(r'danger-full-access|bypassPermissions|--dangerously-skip-permissions|'
                     r'--yolo|Bash\(\*\)|sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{24,}', content, re.I):
            errors.append(name + " unsafe permissions or possible credential")
        for key in ("mcpServers", "mcp_servers", "servers"):
            for server in data.get(key, {}).values():
                command = str(server.get("command", "")).lower()
                args = server.get("args", [])
                if command in ("npx", "npx.cmd", "uvx"):
                    pattern = (r"(?:@[\w.-]+/)?[\w.-]+@\d+\.\d+\.\d+" if command != "uvx"
                               else r"[\w.-]+==\d+\.\d+\.\d+")
                    values = [v for v in args if v not in ("-y", "--yes", "--from")]
                    if not values or not re.fullmatch(pattern, values[0]):
                        errors.append(name + " unpinned MCP package")
    if hashes != pins:
        errors.append("Agent configuration changed. Review before updating the manifest.")
    return dict(hashes=hashes, errors=errors)


def route(root, area):
    skills = root/".agents/skills"
    selected = {"common"}
    for file, pack in [("go.mod","golang"), ("Cargo.toml","rust"), ("pyproject.toml","python"),
                       ("requirements.txt","python"), ("tsconfig.json","typescript")]:
        if (root/file).exists():
            selected.add(pack)
    if (root/"package.json").exists():
        pkg = json.loads((root/"package.json").read_text(encoding="utf-8-sig"))
        deps = set(pkg.get("dependencies", {})) | set(pkg.get("devDependencies", {}))
        selected.update(deps & {"typescript", "react", "react-native"})
        if "next" in deps:
            selected.update(["web", "react", "typescript"])
    if area == "database" or (root/"supabase").is_dir():
        selected.add("database")
    role, lead = {
        "architecture": ("architect","product-architecture"), "requirements": ("planner","spec-to-slice"),
        "implement": ("tdd-guide","debug-and-regression"), "security": ("security-reviewer","security-threat-model"),
        "database": ("database-reviewer","multi-tenant-data-isolation"), "ui": ("a11y-architect","saas-product-ux"),
        "performance": ("performance-optimizer","verify-user-journey"), "build": ("build-error-resolver","debug-and-regression"),
        "review": ("code-reviewer","review-and-integrate"), "cleanup": ("refactor-cleaner","architecture-drift-detection"),
        "docs": ("doc-updater","agent-context-handoff"), "journey": ("e2e-runner","verify-user-journey"),
        "improve": ("code-reviewer","weekly-factory-improvement")}[area]
    file = skills/lead/"SKILL.md"
    return dict(lead=lead, specialist=role, rules=sorted(selected), skill_bytes=file.stat().st_size,
                references=["agents/"+role+".md"] + ["rules/"+p+"/coding-style.md"
                    if p != "database" else "agents/database-reviewer.md" for p in sorted(selected)])


def audit():
    if toolkit.CACHE.is_relative_to(ROOT):
        raise ValueError("External cache required")
    toolkit.CACHE.mkdir(parents=True, exist_ok=True)
    root = toolkit.source(toolkit.ECC)
    for path in ["agents/"+s+".md" for s in ROLES] + ["rules/"+p+"/coding-style.md" for p in PACKS]:
        f = root/path
        if not f.resolve().is_relative_to(root) or not f.read_text(encoding="utf-8").strip():
            raise ValueError(path)
    return dict(roles=len(ROLES), packs=len(PACKS), revision=toolkit.SOURCES[toolkit.ECC])


def shield(root):
    cli = ROOT/"factory/shield/node_modules/ecc-agentshield/dist/index.js"
    if not cli.is_file():
        raise ValueError("Run npm ci --prefix factory/shield --ignore-scripts first")
    result = subprocess.run(["node", str(cli), "scan", "--path", str(root),
                             "--format", "json", "--min-severity", "high"],
                            capture_output=True, timeout=90)
    findings = json.loads(result.stdout)["findings"]
    return dict(errors=[f["category"] for f in findings] or (["scanner failure"] if result.returncode else []))


def health(root):
    report = scan(root)
    entries = list(root.glob(".agents/skills/*/SKILL.md"))
    names = [re.search(r"^name: (.+)$", p.read_text(encoding="utf-8-sig"), re.M) for p in entries]
    if not entries or any(not n or n[1].strip() != p.parent.name for n,p in zip(names, entries)):
        report["errors"].append("Missing or mismatched skill names")
    report.update(skills=len(entries), catalog_bytes=sum(p.stat().st_size for p in entries),
                  instructions_bytes=(root/"AGENTS.md").stat().st_size,
                  available={n: bool(shutil.which(n)) for n in ("git","python","node","npm","codex","claude","gh")})
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["route","audit","scan","staged","health","shield"])
    parser.add_argument("area", nargs="?", default="implement")
    parser.add_argument("--checkout", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        output = {"scan":lambda:scan(args.checkout.resolve()), "staged":lambda:scan(ROOT,True),
                  "route":lambda:route(ROOT,args.area), "audit":audit,
                  "health":lambda:health(ROOT), "shield":lambda:shield(ROOT)}[args.action]()
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError, AttributeError) as exc:
        parser.error("Check input, dependencies and selected area ("+type(exc).__name__+")")
    print(json.dumps(output, sort_keys=True))
    if output.get("errors"):
        sys.exit(1)
