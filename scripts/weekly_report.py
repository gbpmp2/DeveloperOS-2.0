"""Summarize a weekly update without running candidate code in a write job."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

CHECKS = {
    "template": {
        "launchers": "Launchers and account isolation",
        "plugins": "Superpowers and TokenEconomizer",
        "updater": "Updater and reporting safeguards",
        "generation": "Product generation",
        "catalog": "Skill catalog, links and routing",
        "factory": "Factory, handoff and FreeHand tests",
        "policy": "Skill policy",
        "smoke": "Generated CLI smoke tests",
    },
    "workers": {"gruntas": "Gruntas install and version", "qmd": "QMD indexing and search"},
}


JOB_CHECKS = {
    "security_secrets": "Gitleaks history scan",
    "security_workflows": "Zizmor workflow review",
    "security_policy": "Conftest worker policy",
    "security_dependencies": "OSV dependency scan",
    "quality": "Desktop and mobile UI, accessibility, design and architecture",
    "integrations": "ECC references, AgentShield, MCP configuration, Skill-Up dry runs, external guides, agent tools, queue and isolated worker",
    "adapters_python": "Serena, Spec Kit, Graphify and OpenViking CLI checks",
    "adapters_node": "Context7, Storybook and Promptfoo smoke tests",
    "adapters_cli": "GitHub Agentic Workflows, firewall and OpenSSF CLI checks",
}


def pins(read):
    plugins = json.loads(read("scripts/plugins.json"))
    worker = read("template/factory/worker_tools.py")
    sp = plugins["superpowers"]
    values = {"Superpowers": f"{sp['version']} ({sp['sha'][:12]})",
              "TokenEconomizer": plugins["TokenEconomizer"]["sha"][:12]}
    for name in ("QMD", "Gruntas"):
        values[name] = re.search(rf'^{name.upper()} = "([\d.]+)"', worker, re.M)[1]
    return values


def changes():
    old = pins(lambda path: subprocess.check_output(["git", "show", f"HEAD:{path}"], text=True))
    new = pins(lambda path: Path(path).read_text(encoding="utf-8"))
    return [f"{name} from `{old[name]}` to `{value}`"
            for name, value in new.items() if value != old[name]]


def summarize(pr, sha, base, results, updates, run):
    rows = []
    reasons = []
    for job, checks in CHECKS.items():
        suite = results.get(job, {})
        if suite.get("result") != "success":
            reasons.append(f"{job} suite did not pass")
        for key, label in checks.items():
            state = suite.get("outputs", {}).get(key)
            if state not in ("success", "failure", "cancelled", "skipped"):
                state = "missing"
            rows.append(f"| {label} | {state} |")
            if state != "success" and suite.get("result") == "success":
                reasons.append(f"{label} lacks a passing result")
    for job, label in JOB_CHECKS.items():
        state = results.get(job, {}).get("result")
        if state not in ("success", "failure", "cancelled", "skipped"):
            state = "missing"
        rows.append(f"| {label} | {state} |")
        if state != "success":
            reasons.append(f"{label} did not pass")
    if pr is None:
        if sha != base:
            reasons.append("unrecognized baseline")
        verdict = "Hold" if reasons else "Passed"
        return not reasons, "\n".join([
            f"## No new draft. {verdict} on baseline {sha}", "",
            "| Check | Result |", "|---|---|", *rows, "", f"[Run logs]({run})"])
    if pr["head"]["sha"] != sha or pr["base"]["sha"] != base:
        reasons.append("the PR head or base changed during testing")
    if pr["state"] != "open" or pr.get("mergeable") is not True:
        reasons.append("GitHub has not confirmed a conflict-free open PR")
    if not updates:
        reasons.append("no recognized pin changes")
    verdict = ("**Hold.** " + ". ".join(reasons) + "." if reasons else
               "**Compatible in CI.** Review the upstream diff and checksums before merging manually.")
    lines = ["## Weekly compatibility report", "", verdict, "", "### Changes",
             *[f"- {change}" for change in updates], "", "| Check | Result |", "|---|---|", *rows,
             "", f"Tested `{sha}` against `{base[:12]}`. [Run logs]({run})",
             "", "Linux checks cover compatibility. Signed-in provider sessions, other platforms "
             "and upstream security require separate review. Recheck after any revision change."]
    return not reasons, "\n".join(lines)


def api(path, **fields):
    command = ["gh", "api", "repos/" + os.environ["GITHUB_REPOSITORY"] + "/" + path]
    for key, value in fields.items():
        command.extend(["-f", f"{key}={value}"])
    return json.loads(subprocess.check_output(command, text=True))


def publish(env):
    number, sha = env["PR_NUMBER"], env["TESTED_SHA"]
    if (number and not number.isdecimal()) or not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Invalid PR number or commit")
    pr = api("pulls/" + number) if number else None
    if number and (pr["head"]["repo"]["full_name"] != env["GITHUB_REPOSITORY"]
            or not re.fullmatch(r"codex/upstream-pins-\d+", pr["head"]["ref"])
            or pr["user"]["login"] != "github-actions[bot]"):
        raise ValueError("Unexpected update branch")
    run = f"{env['GITHUB_SERVER_URL']}/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}"
    ok, body = summarize(pr, sha, env["GITHUB_SHA"], json.loads(env["RESULTS"]),
                         json.loads(env.get("CHANGES") or "[]"), run)
    with open(env["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        print(body, file=summary)
    if not number:
        if not ok:
            raise SystemExit("Baseline compatibility failed")
        return
    api(f"issues/{number}/comments", body=body)
    api("statuses/" + sha, state="success" if ok else "failure",
        context="DeveloperOS / weekly compatibility", target_url=run,
        description="Passed. Manual review required." if ok else "Hold. See the PR report.")
    if not ok:
        raise SystemExit("Compatibility review on hold")


if __name__ == "__main__":
    if sys.argv[1:] == ["changes"]:
        print(json.dumps(changes()))
    else:
        publish(os.environ)
