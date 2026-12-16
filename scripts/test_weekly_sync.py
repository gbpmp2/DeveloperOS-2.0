import unittest
from unittest.mock import patch
import weekly_sync as sync


class WeeklySync(unittest.TestCase):
    def setUp(self):
        self.pr = {"head": {"ref": "codex/upstream-pins-42", "sha": "a"*40,
                            "repo": {"full_name": sync.PUBLIC}},
                   "user": {"login": "github-actions[bot]"}}
        self.ok = {"state": "success", "creator": self.pr["user"],
                   "context": "DeveloperOS / weekly compatibility"}

    def test_shared_tree(self):
        sync.compare({"README.md": 1, "code": 2}, {"README.md": 3, "code": 2})
        for key in ["template/README.md", "scripts/plugins.json", ".github/workflows/template.yml"]:
            with self.assertRaises(ValueError):
                sync.compare({key: "x"}, {key: "y"})

    @patch("weekly_sync.upstreams.api")
    def test_ignore_forks_refuse_duplicate_or_untrusted(self, api):
        api.return_value = [self.pr]
        self.assertIsNone(sync.draft(sync.PRIVATE))
        api.return_value = [self.pr, self.pr]
        with self.assertRaises(ValueError):
            sync.draft(sync.PUBLIC)
        api.return_value = [dict(self.pr, user={"login":"unknown"})]
        with self.assertRaises(ValueError):
            sync.draft(sync.PUBLIC)

    @patch("weekly_sync.upstreams.api")
    def test_only_latest_bot_success(self, api):
        for status in ([], [dict(self.ok, state="failure"), self.ok],
                       [dict(self.ok, creator={"login":"other"})]):
            api.side_effect = [[], [self.pr], status]
            with self.assertRaisesRegex(ValueError, "lacks passing"):
                sync.resolve(sync.PRIVATE)

    @patch("weekly_sync.snapshot", return_value={"QMD":"1.2.3"})
    @patch("weekly_sync.inventory", return_value={"scripts": "ok"})
    @patch("weekly_sync.upstreams.api")
    def test_private_follows_verified_candidate_or_merged_main(self, api, tree, snapshot):
        for replies in ([[], [self.pr], [self.ok]], [[], [], {"sha":"a"*40}]):
            api.side_effect = replies
            existing, versions, expected = sync.resolve(sync.PRIVATE)
            self.assertIsNone(existing)
            snapshot.assert_called_with(sync.PUBLIC,"a"*40)
            self.assertEqual(versions["QMD"],"1.2.3")
            self.assertEqual(expected, {"scripts":"ok"})

    @patch("weekly_sync.upstreams.api", return_value=[])
    def test_unrelated_copy_is_independent(self, api):
        self.assertEqual(sync.resolve("example/copy"), (None,None,None))
        self.assertEqual(api.call_count,1)

    @patch("weekly_sync.upstreams.api")
    def test_release_must_match(self, api):
        api.return_value = dict(tag_name="v1.2.3", draft=False, prerelease=False)
        args = ("tobi/qmd","QMD",{"QMD":"1.2.3"})
        self.assertEqual(sync.upstreams.selected_release(*args)[0], "1.2.3")
        for field, value in (("draft", True), ("prerelease", True), ("tag_name", "v2.0.0")):
            api.return_value = dict(tag_name="v1.2.3", draft=False, prerelease=False)
            api.return_value[field] = value
            with self.assertRaises(ValueError):
                sync.upstreams.selected_release(*args)

    @patch("weekly_sync.inventory")
    @patch("weekly_sync.snapshot", return_value={"QMD":"1.2.3"})
    @patch("weekly_sync.draft")
    def test_public_reuses_same_draft(self, draft, snapshot, inventory):
        draft.return_value = self.pr
        existing, versions, _ = sync.resolve(sync.PUBLIC)
        self.assertEqual(existing["head"]["sha"], "a"*40)
        self.assertEqual(versions["QMD"], "1.2.3")
        inventory.assert_called_once_with(sync.PUBLIC, "a"*40)

    @patch("weekly_sync.upstreams.api")
    def test_truncated_inventory_fails(self, api):
        api.return_value = {"truncated": True}
        with self.assertRaises(ValueError):
            sync.inventory(sync.PUBLIC, "a"*40)
