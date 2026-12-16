import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import weekly_report as report


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.sha = "a" * 40
        self.pr = {"user": {"login": "github-actions[bot]"}, "head": {"sha": self.sha, "repo": {"full_name": "org/repo"},
                            "ref": "codex/upstream-pins-42"},
                   "base": {"sha": "baseline"}, "state": "open", "mergeable": True}
        self.results = {name: {"result": "success", "outputs": dict.fromkeys(checks, "success")}
                        for name, checks in report.CHECKS.items()}

        self.results.update({job: {"result": "success"} for job in report.JOB_CHECKS})

    def test_complete_integration_matrix_is_required(self):
        self.assertEqual(9, len(report.JOB_CHECKS))
        for name, label in report.JOB_CHECKS.items():
            with self.subTest(job=name):
                self.assertIn(f"| {label} | success |", self.check()[1])
                for result in ("cancelled", "failure", "skipped", None, "unexpected"):
                    with patch.dict(self.results, {name: {"result": result}}):
                        self.assertFalse(self.check()[0])
                saved = self.results.pop(name)
                self.assertFalse(self.check()[0])
                self.results[name] = saved

    def test_baseline_only_does_not_post(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(report, "api") as api:
            env = dict(PR_NUMBER="", TESTED_SHA=self.sha, GITHUB_SHA=self.sha,
                       GITHUB_SERVER_URL="https://github.com", GITHUB_REPOSITORY="org/repo",
                       GITHUB_RUN_ID="42", GITHUB_STEP_SUMMARY=str(Path(folder)/"summary"),
                       RESULTS=json.dumps(self.results))
            report.publish(env)
            self.assertIn("No new draft", Path(env["GITHUB_STEP_SUMMARY"]).read_text())
            env["RESULTS"] = "{}"
            with self.assertRaises(SystemExit):
                report.publish(env)
            api.assert_not_called()

    def check(self):
        return report.summarize(self.pr, self.sha, "baseline", self.results, ["QMD update"], "url")

    def test_nonpassing_checks(self):
        for state in ("failure", "skipped", "cancelled", "", "unknown"):
            with self.subTest(state=state):
                self.results["workers"]["outputs"]["qmd"] = state
                self.assertFalse(self.check()[0])

    def test_missing_job_and_failed_suite(self):
        self.results["template"]["result"] = "failure"
        self.assertFalse(self.check()[0])
        del self.results["template"]
        self.assertFalse(self.check()[0])

    def test_stale_or_unmergeable(self):
        self.pr["mergeable"] = None
        self.assertFalse(self.check()[0])
        self.pr["mergeable"] = True
        for ref in ("head", "base"):
            with patch.dict(self.pr[ref], sha="other"):
                self.assertFalse(self.check()[0])

    def test_publish_without_approval_or_merge(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(report, "api") as api:
            api.return_value = self.pr
            env = dict(PR_NUMBER="12", TESTED_SHA=self.sha, GITHUB_REPOSITORY="org/repo",
                       GITHUB_SERVER_URL="https://github.com", GITHUB_SHA="baseline", GITHUB_RUN_ID="42",
                       GITHUB_STEP_SUMMARY=str(Path(folder) / "summary"), RESULTS=json.dumps(self.results),
                       CHANGES=json.dumps(["Gruntas update"]))
            report.publish(env)
            self.assertEqual([item.args[0] for item in api.call_args_list],
                             ["pulls/12", "issues/12/comments", "statuses/" + self.sha])
            self.assertEqual(api.call_args.kwargs["state"], "success")
            self.assertIn("Gruntas update", api.call_args_list[1].kwargs["body"])
            env["RESULTS"] = "{}"
            with self.assertRaises(SystemExit):
                report.publish(env)
            self.assertEqual(api.call_args.kwargs["state"], "failure")
