"""Compare reviewed pins with upstream. Never execute candidate code here."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PINS = ROOT / "scripts/plugins.json"
REFS = ROOT / "scripts/references.json"
WORKER = ROOT / "template/factory/worker_tools.py"


def api(path):
    headers = {"User-Agent": "developer-os-upstream-check"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com/repos/" + path,
                                                       headers=headers), timeout=30) as response:
        return json.load(response)


def revision(repo, ref="HEAD"):
    result = subprocess.check_output(["git", "ls-remote", f"https://github.com/{repo}.git",
                                      ref, ref + "^{}"], timeout=30, text=True,
                                     env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    sha = result.splitlines()[-1].split()[0]
    if not re.fullmatch("[a-f0-9]{40}", sha):
        raise ValueError(repo)
    return sha


def reference(repo):
    try:
        return repo, revision(repo)
    except (subprocess.SubprocessError, IndexError, ValueError):
        return repo, None


def references(record):
    links = subprocess.check_output(["git", "grep", "-hoE",
        r"https://github.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", "--", "*.md"], cwd=ROOT, text=True)
    repos = {link.removeprefix("https://github.com/").removesuffix(".git")
             for link in links.splitlines()} - {"obra/superpowers", "microsoft/TokenEconomizer",
                                                 "tobi/qmd", "gruntas/gruntas", "actions/checkout"}
    pins = json.loads((ROOT / "template/factory/sources.json").read_text())
    repos.update(pins)
    old = json.loads(REFS.read_text()) if REFS.exists() else {}
    with ThreadPoolExecutor(4) as pool:
        for repo, sha in pool.map(reference, sorted(repos)):
            if not sha:
                print(f"- Unavailable reference [{repo}](https://github.com/{repo})")
            elif sha != old.get(repo, pins.get(repo)):
                prior = old.get(repo, pins.get(repo))
                target = f"compare/{prior}...{sha}" if prior else f"commit/{sha}"
                print(f"- Review [{repo}](https://github.com/{repo}/{target})")
                old[repo] = sha
    if record:
        REFS.write_text(json.dumps(old, indent=2, sort_keys=True) + "\n")


def release(repo):
    data = api(repo + "/releases/latest")
    if not re.fullmatch(r"v\d+\.\d+\.\d+", data["tag_name"]):
        raise ValueError(f"Unexpected release for {repo}")
    return data["tag_name"][1:], data


def selected_release(repo, name, versions):
    if versions is None:
        return release(repo)
    version = versions[name]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Invalid selected version")
    tag = "v" + version
    data = api(repo + "/releases/tags/" + tag)
    if data["tag_name"] != tag or data["draft"] or data["prerelease"]:
        raise ValueError("Expected a published stable release")
    return version, data


def update(write, versions=None):
    pins = json.loads(PINS.read_text())
    sp = pins["superpowers"]
    version, _ = selected_release(sp["repo"], "superpowers", versions)
    sha = revision(sp["repo"], "refs/tags/v" + version)
    if version == sp["version"] and sha != sp["sha"]:
        raise ValueError("Superpowers release tag moved. Review upstream.")
    if version != sp["version"]:
        print(f"- Superpowers {sp['version']} -> {version}")
        sp.update(version=version, sha=sha)
    te = pins["TokenEconomizer"]
    head = revision(te["repo"])
    if versions is not None and versions["TokenEconomizer"] != head:
        selected = versions["TokenEconomizer"]
        if not re.fullmatch("[0-9a-f]{40}", selected):
            raise ValueError("Invalid TokenEconomizer revision")
        info = api(f"{te['repo']}/compare/{selected}...{head}")
        if info["status"] != "ahead" or info["merge_base_commit"]["sha"] != selected:
            raise ValueError("TokenEconomizer revision outside upstream history")
        head = selected
    if head != te["sha"]:
        print(f"- Review [TokenEconomizer changes](https://github.com/{te['repo']}/compare/{te['sha']}...{head})")
        te["sha"] = head
    code = WORKER.read_text()
    guide = ROOT / "template/docs/worker-tools.md"
    docs = guide.read_text()
    for tool, repo in (("QMD", "tobi/qmd"), ("GRUNTAS", "gruntas/gruntas")):
        old = re.search(rf'^{tool} = "([\d.]+)"', code, re.M)[1]
        new, data = selected_release(repo, tool, versions)
        if old == new:
            continue
        if tool == "GRUNTAS":
            assets = {asset["name"]: asset["digest"] for asset in data["assets"]}
            def digest(match):
                target = match[1]
                ext = "zip" if target.startswith("windows") else "tar.gz"
                value = assets[f"gruntas_{new}_{target}.{ext}"]
                if not re.fullmatch("sha256:[a-f0-9]{64}", value or ""):
                    raise ValueError(target)
                return f'"{target}": "{value[7:]}"'
            code, count = re.subn(r'"(\w+_\w+)": "[a-f0-9]{64}"', digest, code)
            if count != 5:
                raise ValueError("Review Gruntas platform matrix")
        print(f"- {tool} {old} -> {new}")
        code = code.replace(f'{tool} = "{old}"', f'{tool} = "{new}"')
        docs = docs.replace(old, new)
    if write:
        PINS.write_text(json.dumps(pins, indent=2) + "\n")
        WORKER.write_text(code)
        guide.write_text(docs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="stage candidate versions in working files")
    parser.add_argument("--record-references", action="store_true", help="record current reference heads")
    args = parser.parse_args()
    update(args.apply)
    references(args.record_references)
