import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class ContextEvidence(unittest.TestCase):
    def test_full_patch_is_recoverable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cli = root / "factory" / "context.py"
            cli.parent.mkdir()
            shutil.copyfile(Path(__file__).with_name("context.py"), cli)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            changed = root / "notes.txt"
            changed.write_text("example line\n" * 4000)
            subprocess.run(["git", "add", "notes.txt"], cwd=root, check=True)
            changed.write_text("edited\n")
            cmd = [sys.executable, str(cli)]
            inline = subprocess.check_output(cmd + ["--patch"])
            summary = subprocess.check_output(cmd + ["--patch-file"])
            self.assertLess(len(summary), len(inline))
            record = json.loads(summary)
            path = Path(record["path"])
            self.addCleanup(path.unlink, missing_ok=True)
            self.assertFalse(path.is_relative_to(root))
            self.assertEqual(record["bytes"], len(inline))
            self.assertEqual(path.read_bytes(), inline)
            self.assertIn(b"+edited", inline)
            self.assertNotIn(b"example line", summary)
