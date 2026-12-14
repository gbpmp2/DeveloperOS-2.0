import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


LAUNCHER = Path(__file__).resolve().with_name("run-freehand.sh")
REQUIRED_TOOLS = ("bash", "git", "timeout")


@unittest.skipUnless(
    all(shutil.which(tool) for tool in REQUIRED_TOOLS),
    "FreeHand launcher tests require bash, git, and timeout",
)
class FreeHandLauncher(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.checkout = self.root / "checkout"
        self.checkout.mkdir()
        self.task_file = self.root / "task.txt"
        self.task_file.write_text("Make the approved change.\n")
        self.prompt_file = self.root / "prompt.txt"
        self.tmpdir = self.root / "tmp"
        self.tmpdir.mkdir()
        self.bin = self.root / "bin"
        self.bin.mkdir()

        self.git("init", "--quiet")
        self.git("config", "user.name", "FreeHand Test")
        self.git("config", "user.email", "freehand-test@example.invalid")
        (self.checkout / "tracked.txt").write_text("before\n")
        self.git("add", "tracked.txt")
        self.git("commit", "--quiet", "-m", "initial")

        self.env = os.environ.copy()
        self.env["PATH"] = os.pathsep.join((str(self.bin), self.env.get("PATH", "")))
        self.env["TMPDIR"] = str(self.tmpdir)
        self.env["PROMPT_FILE"] = str(self.prompt_file)
        self.write_stub(
            "printf '%s\\n' \"$2\" > \"$PROMPT_FILE\"\n"
            "printf 'FreeHand stub completed\\n'\n"
        )

    def git(self, *args):
        return subprocess.run(
            ["git", *args],
            cwd=self.checkout,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def write_stub(self, body):
        stub = self.bin / "freehand"
        stub.write_text("#!/usr/bin/env bash\nset -euo pipefail\n" + body)
        stub.chmod(0o755)

    def run_launcher(self, *args, cwd=None, env=None):
        return subprocess.run(
            ["bash", str(LAUNCHER), *map(str, args)],
            cwd=cwd or self.checkout,
            env=env or self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def report_dir(self, result):
        match = re.search(r"^FreeHand reports: (.+)$", result.stdout, re.MULTILINE)
        self.assertIsNotNone(match, result.stdout)
        return Path(match.group(1))

    def assert_usage_error(self, result):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertNotIn("FreeHand reports:", result.stdout)

    def test_success_reports_all_changes_and_prompt(self):
        self.write_stub(
            "printf '%s\\n' \"$2\" > \"$PROMPT_FILE\"\n"
            "printf 'FreeHand stub completed\\n'\n"
            "printf 'after\\n' > tracked.txt\n"
            "printf 'new file\\n' > new.txt\n"
            "printf 'committed file\\n' > committed.txt\n"
            "git add tracked.txt committed.txt\n"
            "git commit --quiet -m 'harness commit'\n"
        )

        result = self.run_launcher(self.checkout, self.task_file, "10")

        self.assertEqual(result.returncode, 0, result.stderr)
        report = self.report_dir(result)
        details = dict(line.split("=", 1) for line in (report / "result").read_text().splitlines())
        self.assertEqual(details["exit_code"], "0")
        self.assertNotEqual(
            (report / "start-revision").read_text().strip(),
            (report / "end-revision").read_text().strip(),
        )
        patch = (report / "changes.patch").read_text()
        for path in ("tracked.txt", "new.txt", "committed.txt"):
            self.assertIn("diff --git a/{0} b/{0}".format(path), patch)
        self.assertEqual((report / "summary.txt").read_text(), "FreeHand stub completed\n")
        self.assertTrue(self.prompt_file.read_text().startswith("Read AGENTS.md"))
        self.assertIn("?? new.txt", (report / "git-status.txt").read_text())
        self.assertNotIn("new.txt", self.git("ls-files").stdout.splitlines())
        self.assertIn("?? new.txt", self.git("status", "--porcelain").stdout)

    def test_stub_exit_code_is_preserved(self):
        self.write_stub(
            "printf '%s\\n' \"$2\" > \"$PROMPT_FILE\"\n"
            "printf 'FreeHand stub failed\\n'\n"
            "exit 3\n"
        )

        result = self.run_launcher(self.checkout, self.task_file, "10")

        self.assertEqual(result.returncode, 3)
        report = self.report_dir(result)
        self.assertIn("exit_code=3", (report / "result").read_text())

    def test_timeout_returns_124(self):
        self.write_stub(
            "printf '%s\\n' \"$2\" > \"$PROMPT_FILE\"\n"
            "sleep 30\n"
        )

        result = self.run_launcher(self.checkout, self.task_file, "1")

        self.assertEqual(result.returncode, 124, result.stderr)
        report = self.report_dir(result)
        self.assertIn("exit_code=124", (report / "result").read_text())

    def test_wrong_argument_count_returns_two(self):
        self.assert_usage_error(self.run_launcher(self.checkout, self.task_file))

    def test_empty_task_file_returns_two(self):
        empty_task = self.root / "empty-task.txt"
        empty_task.touch()
        self.assert_usage_error(self.run_launcher(self.checkout, empty_task, "10"))

    def test_zero_timeout_returns_two(self):
        self.assert_usage_error(self.run_launcher(self.checkout, self.task_file, "0"))

    def test_non_numeric_timeout_returns_two(self):
        self.assert_usage_error(self.run_launcher(self.checkout, self.task_file, "abc"))

    def test_dirty_checkout_returns_two(self):
        (self.checkout / "untracked.txt").write_text("dirty\n")
        self.assert_usage_error(self.run_launcher(self.checkout, self.task_file, "10"))

    def test_checkout_subdirectory_returns_two(self):
        subdirectory = self.checkout / "nested"
        subdirectory.mkdir()
        self.assert_usage_error(
            self.run_launcher(subdirectory, self.task_file, "10", cwd=subdirectory)
        )

    def test_missing_freehand_returns_two(self):
        minimal_bin = self.root / "minimal-bin"
        minimal_bin.mkdir()
        for tool in ("bash", "git", "timeout", "realpath", "cat", "mktemp", "dirname"):
            target = shutil.which(tool)
            if target:
                (minimal_bin / tool).symlink_to(target)
        env = self.env.copy()
        env["PATH"] = str(minimal_bin)

        self.assert_usage_error(self.run_launcher(self.checkout, self.task_file, "10", env=env))


if __name__ == "__main__":
    unittest.main()
