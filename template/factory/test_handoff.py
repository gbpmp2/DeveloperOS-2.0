import unittest

from handoff import redact


class HandoffTest(unittest.TestCase):
    def test_redaction(self):
        for sample in [
            'API_KEY=samplevalue', '"access_token": "samplevalue"',
            'Authorization: Bearer samplevalue', 'https://user:samplevalue@example.invalid',
            '-----BEGIN PRIVATE KEY-----\nsamplevalue\n-----END PRIVATE KEY-----',
            'github_pat_samplevalue', 'Bearer samplevalue',
        ]:
            with self.subTest(sample=sample):
                self.assertNotIn('samplevalue', redact(sample))

    def test_retains_task_evidence(self):
        note = 'WO-42 at abc1234\nSee docs/architecture.md\nRun python factory/test_runtime.py'
        self.assertEqual(redact(note), note)


if __name__ == "__main__":
    unittest.main()
