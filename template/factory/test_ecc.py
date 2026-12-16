from pathlib import Path
import json
import tempfile
import subprocess
import unittest

import ecc
from signals import costs, lessons, review
from queue_plan import check


class ECCChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_configuration_approval_and_drift(self):
        file = self.root/".mcp.json"
        (self.root/"factory").mkdir()
        def approve(args):
            file.write_text(json.dumps({"mcpServers":{"demo":{"command":"npx","args":args}}}))
            (self.root/ecc.LOCK).write_text(json.dumps(ecc.scan(self.root)["hashes"]))
        approve(["-y","demo@1.2.3"])
        self.assertFalse(ecc.scan(self.root)["errors"])
        file.write_text("{}")
        self.assertTrue(ecc.scan(self.root)["errors"])
        approve(["demo@latest"])
        self.assertTrue(ecc.scan(self.root)["errors"])

    def test_index_is_checked_even_if_worktree_is_clean(self):
        subprocess.run(["git","init","-q"],cwd=self.root,check=True)
        file = self.root/".mcp.json"
        file.write_text('{"mcpServers":{"bad":{"command":"npx","args":["tool"]}}}')
        subprocess.run(["git","add",".mcp.json"],cwd=self.root,check=True)
        file.unlink()
        self.assertTrue(ecc.scan(self.root, staged=True)["errors"])
        self.assertFalse(ecc.scan(self.root)["errors"])

    def test_permissions_even_after_manifest_update(self):
        (self.root/".codex").mkdir()
        (self.root/".codex/config.toml").write_text('sandbox_mode="danger-full-access"')
        self.assertGreater(len(ecc.scan(self.root)["errors"]),1)

    def test_route(self):
        for area in "architecture requirements implement security database ui performance build review cleanup docs journey improve".split():
            self.assertIn(ecc.route(ecc.ROOT,area)["specialist"],ecc.ROLES)
        (self.root/"package.json").write_text('{"dependencies":{"next":"1.0.0"}}')
        f = self.root/".agents/skills/saas-product-ux/SKILL.md"
        f.parent.mkdir(parents=True)
        f.write_text("demo")
        self.assertEqual(ecc.route(self.root,"ui")["rules"],["common","react","typescript","web"])

    def test_cost_snapshot(self):
        usage = dict(session_id="w", input_tokens=10, output_tokens=2, cache_read_tokens=8,
                     cache_write_tokens=2, timestamp="2026-01-01T00:00:00Z", estimated_cost_usd=0.1)
        rows = [usage, dict(usage,timestamp="2026-01-01T00:01:00Z",estimated_cost_usd=0.2),
                dict(usage,session_id="review"), dict(usage,session_id="excluded")]
        f = self.root/"log"
        f.write_text("\n".join(map(json.dumps,rows)))
        tasks = {"tasks":[dict(task="T1",accepted=True,sessions=["w"]),
                          dict(task="T2",accepted=False,sessions=["review"])]}
        report = costs(f,tasks)
        self.assertEqual(report["usd_per_accepted"],"0.3")
        self.assertEqual(report["cache_share"],0.4)
        self.assertNotIn("excluded",json.dumps(report))
        tasks["tasks"][0]["sessions"].append("missing")
        with self.assertRaises(ValueError):
            costs(f,tasks)

    def test_feedback_isolation(self):
        event = dict(project="one",event="a",journey="private",symptom="slow",version="v1",
                     category="quality",owner="a",reviewer="other",verified=True,share=True,evidence="run")
        rows = [event,event,dict(event,event="b")]
        self.assertEqual(lessons(rows,"one")[0]["occurrences"],2)
        self.assertFalse(lessons(rows,"one")[0]["authorized"])
        self.assertEqual(lessons(rows,"one",True),["quality"])
        rows[-1]["share"] = False
        self.assertEqual(lessons(rows,"one",True),[])
        with self.assertRaises(ValueError):
            lessons(rows,"two")

    def test_review_revision(self):
        order = json.loads((ecc.ROOT/"factory/queue.example.json").read_text())["tasks"][0]["order"]
        sha = "1"*40
        order["evidence"] = {k:dict(sha=sha,status="pass",link="ci") for k in check(order,"ready",None)}
        data = dict(order=order,reviewer="team-b",decision="pass",revision=sha,review_link="review")
        self.assertEqual(review(data,sha)["next"],"manual review")
        for bad in (dict(data,reviewer=" TEAM-A "),dict(data,revision="0"*40)):
            with self.assertRaises(ValueError):
                review(bad,sha)
