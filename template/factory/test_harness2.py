import json
from pathlib import Path
import unittest

import harness2_runner as runner
from harness_experiment import score


class HarnessTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path(__file__).with_name("harness.example.json").read_text())

    def test_isolated_demo(self):
        args = runner.command("/sample", "demo", 2)
        for item in ("--network=none", "--read-only", "--user=65534:65534", "--cap-drop=ALL",
                     "--security-opt=no-new-privileges", "type=bind,src=/sample,dst=/src/harness2,readonly"):
            self.assertIn(item, args)
        self.assertRegex(runner.IMAGE, r"@sha256:[a-f0-9]{64}$")
        self.assertRaises(ValueError, runner.command, "/sample", "demo", 3)
        compile(runner.PROBE, "<probe>", "exec")

    def test_content_free(self):
        self.data["candidate"][0]["evidence"] = "private tenant"
        record, reasons = score(self.data, "routing", 20000000)
        self.assertFalse(reasons)
        self.assertEqual(record["decision"], "manual-review")
        self.assertNotIn("private", json.dumps(record))
        self.assertRaises(ValueError, score, self.data, "tenant-name", 100)

    def test_budget_and_quality(self):
        self.assertIn("experiment over budget", score(self.data, "planning", 1)[1])
        self.data["candidate"][0]["regressions"] = 1
        self.assertEqual(score(self.data, "planning", 20000000)[0]["decision"], "hold")

    def test_unmatched(self):
        self.data["candidate"][0]["fixture"] = "other"
        self.assertRaises(ValueError, score, self.data, "context", 20000000)
