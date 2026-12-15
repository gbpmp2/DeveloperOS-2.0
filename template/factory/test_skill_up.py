import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import skill_up


class EvaluationChecks(unittest.TestCase):
    def test_missing_suite_is_an_error(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(ValueError):
            skill_up.suites(Path(folder))

    def test_live_requires_name(self):
        with patch.object(sys, "argv", ["skill_up.py", "--live"]), self.assertRaises(SystemExit):
            skill_up.main()

    def invoke(self, args, fail=False):
        with tempfile.TemporaryDirectory() as folder, patch.object(sys, "argv", ["skill_up.py", *args]), \
                patch.object(skill_up.toolkit, "CACHE", Path(folder)/"cache"), \
                patch.object(skill_up.toolkit, "install", return_value="skill-up"), \
                patch.object(subprocess, "run") as run:
            if fail:
                run.side_effect = subprocess.CalledProcessError(1, "validate")
            skill_up.main()
            return [c.args[0][1:] for c in run.call_args_list]

    def test_no_model_by_default(self):
        count = len(skill_up.suites(skill_up.ROOT))
        self.assertEqual(self.invoke([]), [["validate"], ["run", "--dry-run"]] * count)

    def test_failed_validation_stops_live_run(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.invoke(["github-source-of-truth", "--live"], fail=True)

    def test_live_reports(self):
        commands = self.invoke(["github-source-of-truth", "--live"])
        self.assertEqual(len(commands), 3)
        self.assertEqual(commands[-1][-4:], ["--format", "junit", "--format", "html"])
