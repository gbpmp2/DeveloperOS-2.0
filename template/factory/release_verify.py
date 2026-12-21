"""Read-only GitHub verification. Run a trusted copy, never code from an untrusted PR."""
import argparse
import json
import os
import re
from pathlib import Path
import urllib.request

from harness_cost import unique

JOBS = ("template workers security_secrets security_workflows security_policy security_dependencies "
        "quality integrations adapters_python adapters_node adapters_cli").split()


def evaluate(data, sha, jobs, artifacts):
    reasons = []
    if (not re.fullmatch("[0-9a-f]{40}", sha) or data.get("head") != sha or
            data.get("sha") != sha or data.get("base") != "main"):
        reasons.append("candidate or base changed")
    if type(data.get("unresolved")) is not int or data["unresolved"] != 0:
        reasons.append("unresolved review threads")
    latest = {}
    for review in data["reviews"]:
        if review["state"] in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
            latest[review["login"].casefold()] = review
    if not isinstance(data["trusted"], list) or not all(isinstance(v, str) and v.strip() for v in data["trusted"]):
        raise ValueError("Expected trusted reviewer list")
    allow = {name.casefold() for name in data["trusted"]} - {data["author"].casefold()}
    if not any(r["state"] == "APPROVED" and r["sha"] == sha and user in allow
               for user, r in latest.items()):
        reasons.append("independent approval missing")
    if any(r["state"] == "CHANGES_REQUESTED" for r in latest.values()):
        reasons.append("changes requested")
    if not jobs or not artifacts:
        reasons.append("empty policy")
    reasons.extend(job for job in jobs if data["checks"].get(job) != "success")
    reasons.extend(name for name in artifacts if data["artifacts"].get(name) is not True)
    for name in ("owner", "rollback", "window", "stop_threshold", "baseline"):
        if not isinstance(data.get(name), str) or not data[name].strip():
            reasons.append(name)
    return dict(decision="HOLD" if reasons else "READY", sha=sha, blockers=reasons)


def github(path, body=None):
    headers = {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "User-Agent": "DeveloperOS"}
    req = urllib.request.Request("https://api.github.com/" + path, headers=headers,
                                 data=json.dumps(body).encode() if body else None)
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.load(response)


def inspect(repo, number, sha, policy):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Invalid repo or SHA")
    root = f"repos/{repo}/"
    pull = root + f"pulls/{number}"
    pr = github(pull)
    if pr["state"] != "open" or pr["head"]["sha"] != sha or pr["head"]["repo"]["full_name"] != repo:
        raise ValueError("Expected open same-repository candidate")
    query = """query($o:String!, $r:String!, $n:Int!) {
        repository(owner:$o,name:$r){pullRequest(number:$n){
        reviewThreads(first:100){nodes{isResolved} pageInfo{hasNextPage}}}}}"""
    owner, project = repo.split("/")
    result = github("graphql", dict(query=query, variables=dict(o=owner, r=project, n=number)))
    if result.get("errors"):
        raise ValueError("Cannot verify threads")
    threads = result["data"]["repository"]["pullRequest"]["reviewThreads"]
    reviews = github(pull + "/reviews?per_page=100")
    if len(reviews) >= 100 or threads["pageInfo"]["hasNextPage"]:
        raise ValueError("Incomplete review history")
    runs = github(root + f"actions/workflows/template.yml/runs?head_sha={sha}&event=pull_request&per_page=100")
    run = next(r for r in runs["workflow_runs"] if r["head_sha"] == sha
               and r["head_branch"] == pr["head"]["ref"] and r["head_repository"]["full_name"] == repo)
    prefix = root + f"actions/runs/{run['id']}/"
    jobs = github(prefix + "jobs?per_page=100")
    artifacts = github(prefix + "artifacts?per_page=100")
    if (jobs["total_count"] != len(jobs["jobs"]) or artifacts["total_count"] != len(artifacts["artifacts"])
            or len({j["name"] for j in jobs["jobs"]}) != len(jobs["jobs"])):
        raise ValueError("Incomplete or ambiguous evidence")
    evidence = [a for a in artifacts["artifacts"] if a["name"] == "browser-evidence"]
    fresh = github(pull)
    data = dict(sha=policy["sha"], head=fresh["head"]["sha"], base=fresh["base"]["ref"],
                author=pr["user"]["login"], trusted=policy["trusted"],
                reviews=[dict(login=r["user"]["login"], sha=r["commit_id"], state=r["state"])
                         for r in reviews if r["user"]["type"] == "User"],
                unresolved=sum(not t["isResolved"] for t in threads["nodes"]),
                checks={j["name"]:j["conclusion"] for j in jobs["jobs"]},
                artifacts={"browser-evidence":len(evidence) == 1 and not evidence[0]["expired"]
                           and evidence[0]["size_in_bytes"] > 0
                           and bool(re.fullmatch("sha256:[0-9a-f]{64}", evidence[0].get("digest") or ""))})
    for field in ("owner", "rollback", "window", "stop_threshold", "baseline"):
        data[field] = policy.get(field)
    report = evaluate(data, sha, JOBS + policy.get("extra_checks", []), ["browser-evidence"])
    if (fresh["draft"] or fresh["mergeable"] is not True or fresh["state"] != "open"
            or fresh["base"]["sha"] != pr["base"]["sha"] or run["conclusion"] != "success"
            or not any(p["number"] == number and p["base"]["sha"] == fresh["base"]["sha"]
                       for p in run["pull_requests"])):
        report["blockers"].append("draft, stale CI base or merge conflict")
        report["decision"] = "HOLD"
    report["run"] = run["html_url"]
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("repo")
    cli.add_argument("number", type=int)
    cli.add_argument("sha")
    cli.add_argument("policy", type=Path)
    args = cli.parse_args()
    try:
        policy = json.loads(args.policy.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
        result = inspect(args.repo, args.number, args.sha, policy)
    except (KeyError, TypeError, ValueError, OSError, StopIteration, AttributeError):
        cli.error("HOLD: incomplete policy, permissions, or GitHub evidence")
    print(json.dumps(result))
    raise SystemExit(int(result["decision"] != "READY"))
