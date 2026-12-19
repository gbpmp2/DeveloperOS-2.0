import unittest
from unittest.mock import patch

import gstack
import toolkit


class GstackChecks(unittest.TestCase):
    def setUp(self):
        self.sha = "a" * 40
        self.report = dict(sha=self.sha, owner="ops", recovery="restore v1", baseline="0 errors",
                           stop_threshold="1 error", window="30 min", blockers=[],
                           checks={name: dict(sha=self.sha, result="pass", evidence="run/1")
                                   for name in ("review", "tests", "ui")})

    def decision(self):
        return gstack.gate(self.report, self.sha, ["ui"])["decision"]

    def test_complete(self):
        self.assertEqual(self.decision(), "READY")

    def test_missing(self):
        for field in self.report:
            with self.subTest(field=field):
                with patch.dict(self.report):
                    del self.report[field]
                    self.assertEqual(self.decision(), "HOLD")

    def test_stale_or_skipped(self):
        for change in (dict(sha="b" * 40), dict(result="skipped"), dict(evidence=" ")):
            with patch.dict(self.report["checks"]["tests"], change):
                self.assertEqual(self.decision(), "HOLD")
        del self.report["checks"]["ui"]
        self.assertEqual(self.decision(), "HOLD")

    def test_blocked(self):
        self.report["blockers"] = ["open defect"]
        self.assertEqual(self.decision(), "HOLD")

    def test_optional_detection(self):
        with patch("pathlib.Path.is_file", return_value=False):
            self.assertEqual(gstack.health()["detected"], [])
        with patch("pathlib.Path.is_file", return_value=True), patch("pathlib.Path.exists", return_value=False):
            self.assertFalse(gstack.health()["detected"][0]["matches_pin"])

    def test_scoped_catalog(self):
        guides = {k for k, v in toolkit.GUIDES.items() if v == toolkit.GSTACK}
        self.assertEqual(len(guides), 12)
        self.assertEqual(toolkit.EXTERNAL["gstack-ship"], (toolkit.GSTACK, "ship"))
        self.assertEqual(toolkit.GUIDES["retro"], "mattpocock/skills")
        self.assertEqual(toolkit.EXTERNAL["gstack-retro"], (toolkit.GSTACK, "retro"))
        self.assertNotIn("land-and-deploy", guides)
