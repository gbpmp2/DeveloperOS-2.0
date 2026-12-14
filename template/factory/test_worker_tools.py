import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import worker_tools as tools


class WorkerTools(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)

    def test_reject_corrupt_archive(self):
        import io
        with patch.object(tools, "TARGET", "linux_amd64"), patch.object(
            tools.urllib.request, "urlopen", return_value=io.BytesIO(b"corrupt")
        ):
            with self.assertRaisesRegex(SystemExit, "checksum"):
                tools.install_gruntas(self.home)
        self.assertFalse((self.home / tools.BINARY).exists())

    @unittest.skipIf(os.name == "nt", "Gruntas runner requires Linux or macOS")
    def test_task_is_single_argument(self):
        folder = self.home / f"gruntas-{tools.GRUNTAS}-{tools.TARGET}"
        folder.mkdir()
        task = "check docs && echo example"
        with patch.object(tools, "HOME", self.home), patch.object(
            tools.sys, "argv", ["worker_tools.py", "gruntas", "run", "codex", "work", task]
        ), patch.object(tools.subprocess, "run") as run:
            tools.main()
        self.assertEqual(run.call_args.args[0][1:], ["run", "codex", "--account", "work", task])
        self.assertEqual(run.call_args.kwargs["cwd"], tools.ROOT)


if __name__ == "__main__":
    unittest.main()
