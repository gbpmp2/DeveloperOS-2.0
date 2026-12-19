"""Fetch only selected, pinned integrations. No global installs or agent startup hooks."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ.get("DEVELOPEROS_TOOLS", Path.home()/".developeros"/"tools")).resolve()
TOOLS = json.loads((HERE/"tools.json").read_text())
SOURCES = json.loads((HERE/"sources.json").read_text())
MARKETING = "coreyhaines31/marketingskills"
PM = "phuryn/pm-skills"
GUIDES = {name: MARKETING for name in (
    "customer-research competitor-profiling product-marketing offers pricing copywriting cro signup "
    "onboarding seo-audit free-tools referrals sales-enablement marketing-loops conversion-tracking "
    "ab-testing analytics churn-prevention launch content-strategy").split()}
GUIDES.update(dict.fromkeys(("interview-script identify-assumptions-new prioritize-assumptions "
                             "market-segments brainstorm-experiments-new prioritize-features").split(), PM))


# Resolve specific upstream layouts rather than guessing from a displayed skill name.
EXTERNAL = {
    "frontend-design": ("anthropics/skills", "skills/frontend-design"),
    "impeccable": ("pbakaus/impeccable", ".agents/skills/impeccable"),
    "design-taste-frontend": ("Leonxlnx/taste-skill", "skills/taste-skill"),
    "web-design-guidelines": ("vercel-labs/agent-skills", "skills/web-design-guidelines"),
    "vercel-react-best-practices": ("vercel-labs/agent-skills", "skills/react-best-practices"),
    "differential-review": ("trailofbits/skills", "plugins/differential-review/skills/differential-review"),
}
for section, names in {
    "engineering": "grill-with-docs domain-modeling to-spec to-tickets improve-codebase-architecture code-review retro",
    "productivity": "grill-me handoff",
}.items():
    for slug in names.split():
        EXTERNAL[slug] = ("mattpocock/skills", f"skills/{section}/{slug}")
ECC = "affaan-m/ECC"
for name in ("continuous-learning-v2 context-budget cost-tracking security-scan "
             "mcp-dependency-review search-first eval-harness verification-loop").split():
    EXTERNAL[name] = (ECC, "skills/" + name)
GSTACK = "garrytan/gstack"
GSTACK_GUIDES = "office-hours plan-ceo-review plan-eng-review plan-design-review design-review qa-only review ship canary retro guard context-save".split()
for folder in GSTACK_GUIDES:
    EXTERNAL["gstack-" + folder if folder in {"ship", "retro"} else folder] = (GSTACK, folder)
GUIDES.update({key: repo for key, (repo, _) in EXTERNAL.items()})


def adapters():
    npx = "npx.cmd" if os.name == "nt" else "npx"
    return {
        "serena": ["uvx", "--from", "serena-agent==2.1.0", "serena"],
        "graphify": ["uvx", "--from", "graphifyy==0.9.130", "graphify"],
        "openviking": ["uvx", "--from", "openviking==0.5.9", "openviking-server"],
        "spec-kit": ["uvx", "--from", "git+https://github.com/github/spec-kit.git@" +
                     SOURCES["github/spec-kit"], "specify"],
        "context7": [npx, "--yes", "@upstash/context7-mcp@4.9.9"],
        "promptfoo": [npx, "--yes", "promptfoo@0.128.0"],
        "storybook": [npx, "--yes", "storybook@11.0.5"],
    }


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def install(name):
    pin = TOOLS[name]
    if platform.system() == "Windows" and platform.machine().lower() in ("amd64", "x86_64") and "windows" in pin:
        pin = pin["windows"]
        name += ".exe"
    elif platform.system() != "Linux" or platform.machine() != "x86_64":
        raise ValueError("Use Linux x86-64 or WSL for the reviewed binaries")
    if not pin["url"].startswith("https://github.com/") or not re.fullmatch("[a-f0-9]{64}", pin["sha256"]):
        raise ValueError("Invalid release pin")
    folder = CACHE / pin["sha256"]
    binary = folder / name
    if not folder.exists():
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            stage = Path(temp)/"stage"
            stage.mkdir()
            package = Path(temp)/"download"
            with urllib.request.urlopen(pin["url"], timeout=120) as src, package.open("wb") as dest:
                shutil.copyfileobj(src, dest)
            if digest(package) != pin["sha256"]:
                raise ValueError("Release hash mismatch")
            if pin["url"].endswith(".zip"):
                with zipfile.ZipFile(package) as archive:
                    members = [m for m in archive.infolist() if not m.is_dir() and Path(m.filename).name == name]
                    if len(members) != 1:
                        raise ValueError(f"Unexpected archive layout for {name}")
                    with archive.open(members[0]) as src, (stage/name).open("wb") as dest:
                        shutil.copyfileobj(src, dest)
            elif pin["url"].endswith(".tar.gz"):
                with tarfile.open(package, "r:gz") as archive:
                    matches = [m for m in archive if m.isfile() and
                               Path(m.name).name in {name, "rtk-oss" if name == "rtk" else name}]
                    if len(matches) != 1:
                        raise ValueError(f"Unexpected archive layout for {name}")
                    with archive.extractfile(matches[0]) as src, (stage/name).open("wb") as dest:
                        shutil.copyfileobj(src, dest)
            else:
                package.rename(stage/name)
            (stage/name).chmod(0o755)
            (stage/"digest").write_text(digest(stage/name))
            stage.rename(folder)
    if digest(binary) != (folder/"digest").read_text():
        raise ValueError("Cached executable changed")
    return binary


def source(repo):
    sha = SOURCES[repo]
    if not re.fullmatch("[0-9a-f]{40}", sha) or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("Invalid source pin")
    root = CACHE/sha
    if not root.exists():
        with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
            stage = Path(tmp)/"repo"
            subprocess.run(["git", "init", "-q", str(stage)], check=True)
            subprocess.run(["git", "fetch", "-q", "--depth=1", f"https://github.com/{repo}.git", sha],
                           cwd=stage, check=True, timeout=180)
            subprocess.run(["git", "checkout", "-q", "--detach", sha], cwd=stage, check=True)
            stage.rename(root)
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip() != sha:
        raise ValueError("Source revision drift")
    if subprocess.check_output(["git", "status", "--porcelain", "--ignored"], cwd=root):
        raise ValueError("Source cache changed")
    return root


def guide(name):
    root = source(GUIDES[name])
    matches = ([root / EXTERNAL[name][1] / "SKILL.md"] if name in EXTERNAL else
               list(root.glob(f"**/skills/{name}/SKILL.md")))
    if len(matches) != 1 or not matches[0].is_file() or not matches[0].resolve().is_relative_to(root):
        raise ValueError(f"Missing or ambiguous guide {name}")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["list", "guide", "source", "install", "run", "audit"])
    parser.add_argument("name", nargs="?")
    parser.add_argument("args", nargs=argparse.REMAINDER)
    a = parser.parse_args()
    if CACHE.is_relative_to(HERE.parent):
        parser.error("Keep external tools outside the checkout")
    CACHE.mkdir(parents=True, exist_ok=True)
    if a.action == "list":
        print(json.dumps(dict(tools=[*TOOLS, *adapters()], guides=list(GUIDES), sources=list(SOURCES))))
    elif a.action == "source":
        print(source(a.name))
    elif a.action == "guide":
        print(guide(a.name))
    elif a.action == "audit":
        for name in GUIDES:
            parts = guide(name).read_text(encoding="utf-8-sig").split("---", 2)
            expected = "retro" if name == "gstack-retro" else name
            if len(parts) != 3 or f"name: {expected}" not in parts[1].splitlines() or not parts[2].strip():
                raise ValueError(name)
        print(f"Verified {len(GUIDES)} external guides")
    elif a.name in adapters():
        return subprocess.call(adapters()[a.name] + (a.args if a.action == "run" else ["--help"]))
    else:
        binary = install(a.name)
        if a.action == "install":
            print(binary)
        else:
            return subprocess.call([str(binary), *a.args])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as e:
        sys.exit(f"Toolkit blocked: {e}")
