"""Offline checks for the scheduled update path."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import upstreams as up


class Updates(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.pins = root / "plugins.json"
        self.pins.write_bytes(up.PINS.read_bytes())
        self.worker = root / "worker_tools.py"
        self.worker.write_bytes(up.WORKER.read_bytes())
        self.guide = root / "template/docs/worker-tools.md"
        self.guide.parent.mkdir(parents=True)
        self.guide.write_text("old")
        pins = json.loads(self.pins.read_text())
        self.heads = {v["repo"]: v["sha"] for v in pins.values()}
        self.versions = {"obra/superpowers": pins["superpowers"]["version"],
                         "tobi/qmd": "99.0.1", "gruntas/gruntas": "99.0.2"}
        self.assets = []
        overrides = patch.multiple(up, ROOT=root, PINS=self.pins, WORKER=self.worker,
                                   revision=lambda repo, *args: self.heads[repo],
                                   release=lambda repo: (self.versions[repo], {"assets": self.assets}))
        overrides.start()
        self.addCleanup(overrides.stop)

    def test_tag_drift(self):
        self.heads["obra/superpowers"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "tag moved"):
            up.update(True)

    def test_incomplete_assets_write_nothing(self):
        before = self.worker.read_bytes()
        with self.assertRaises(KeyError):
            up.update(True)
        self.assertEqual(before, self.worker.read_bytes())

    def test_dry_run_apply_and_repeat(self):
        for target in ("windows_amd64", "darwin_amd64", "darwin_arm64", "linux_amd64", "linux_arm64"):
            ext = "zip" if target.startswith("windows") else "tar.gz"
            self.assets.append({"name": f"gruntas_99.0.2_{target}.{ext}", "digest": "sha256:" + "1"*64})
        before = self.worker.read_bytes()
        up.update(False)
        self.assertEqual(before, self.worker.read_bytes())
        up.update(True)
        after = self.worker.read_text()
        self.assertEqual(after.count("1"*64), 5)
        self.assertIn('QMD = "99.0.1"', after)
        up.update(True)
        self.assertEqual(after, self.worker.read_text())


if __name__ == "__main__":
    unittest.main()
