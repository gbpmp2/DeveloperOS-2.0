"""Build weekly candidates from approved upstream formats. No cross-repository writes."""
import base64
import json
import os
import re
import subprocess

import upstreams
from weekly_report import changes

PUBLIC = "gbpmp2/DeveloperOS-2.0"
PRIVATE = "gbpmp2/saas-agent-os-template"
FILES = ("scripts/plugins.json", "template/factory/worker_tools.py", "template/docs/worker-tools.md")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def draft(repo):
    found = []
    for page in range(1, 11):
        rows = upstreams.api(f"{repo}/pulls?base=main&state=open&per_page=100&page={page}")
        for pr in rows:
            head = pr["head"]
            if not re.fullmatch(r"codex/upstream-pins-\d+", head["ref"]):
                continue
            if (head.get("repo") or {}).get("full_name") != repo:
                continue
            require(pr["user"]["login"] == "github-actions[bot]", "Unrecognized update owner")
            found.append(pr)
        if len(rows) < 100:
            break
    else:
        raise ValueError("PR inventory incomplete")
    require(len(found) < 2, "Resolve duplicate update PRs")
    return found[0] if found else None


def inventory(repo, sha):
    require(re.fullmatch("[0-9a-f]{40}", sha), "Invalid revision")
    data = upstreams.api(f"{repo}/git/trees/{sha}?recursive=1")
    require(not data["truncated"], "Incomplete tree")
    return {i["path"]: (i["mode"], i["sha"]) for i in data["tree"] if i["type"] != "tree"}


def snapshot(repo, sha):
    def read(path):
        response = upstreams.api(f"{repo}/contents/{path}?ref={sha}")
        return base64.b64decode(response["content"]).decode("utf-8")
    plugins = json.loads(read(FILES[0]))
    code = read(FILES[1])
    result = {"superpowers": plugins["superpowers"]["version"],
              "TokenEconomizer": plugins["TokenEconomizer"]["sha"]}
    for name in ("QMD", "GRUNTAS"):
        result[name] = re.search(rf'^{name} = "([\d.]+)"', code, re.M)[1]
    return result


def compare(expected, actual):
    mismatch = sorted(p for p in set(expected) | set(actual)
                      if p != "README.md" and expected.get(p) != actual.get(p))
    require(not mismatch, f"Shared tree drift in {len(mismatch)} paths. Hold for manual review.")


def resolve(repo):
    local = draft(repo)
    source = PUBLIC if repo == PRIVATE else repo
    candidate = draft(source) if source != repo else local
    if source == repo and not candidate:
        return local, None, None
    sha = candidate["head"]["sha"] if candidate else upstreams.api(source + "/commits/main")["sha"]
    if source != repo and candidate:
        statuses = upstreams.api(f"{source}/commits/{sha}/statuses?per_page=100")
        status = next((s for s in statuses if s["context"] == "DeveloperOS / weekly compatibility"), {})
        require(status.get("state") == "success" and status["creator"]["login"] == "github-actions[bot]",
                "Public candidate lacks passing weekly compatibility. Rerun after review.")
    reference = inventory(source, sha)
    print(f"- Source snapshot [{source}@{sha[:12]}](https://github.com/{source}/commit/{sha})")
    return local, snapshot(source, sha), reference


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    local, versions, expected = resolve(repo)
    upstreams.update(True, versions)
    upstreams.references(False)
    subprocess.run(["git", "add", "--", *FILES], check=True)
    tree = subprocess.check_output(["git", "write-tree"], text=True).strip()
    listing = subprocess.check_output(["git", "ls-tree", "-r", "-z", tree]).decode()
    actual = {}
    for entry in listing.rstrip("\0").split("\0"):
        info, path = entry.split("\t", 1)
        mode, _, sha = info.split()
        actual[path] = (mode, sha)
    if expected is not None:
        compare(expected, actual)
        print("- Shared files match the source snapshot (root README excluded).")
    updates = changes()
    if local:
        head = local["head"]["sha"]
        existing = inventory(repo, head)
        require(existing == actual, "Existing draft diverged. Review its changes before retrying.")
        require(updates, "Stale or empty draft needs manual review")
        print(f"- Rechecking existing draft #{local['number']} at {head}")
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            print(f"pr={int(local['number'])}\nsha={head}\nchanges={json.dumps(updates)}", file=out)
    elif updates:
        print("- New draft required")
    else:
        require(subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode == 0,
                "Unexpected non-version changes")
        print("- No pin changes. Testing main.")


if __name__ == "__main__":
    main()
