"""No network calls, credentials or working checkout needed."""
from pathlib import Path
from unittest.mock import patch
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import generate


class TestEventVisibility(unittest.TestCase):
    repository = {"name": "example", "owner": {"login": "broamstuck-cybr"},
                  "visibility": "PUBLIC", "isFork": False, "stargazerCount": 0,
                  "diskUsage": 1, "createdAt": "2024-01-01T00:00:00Z"}
    catalog = {"totalCount": 1, "nodes": [repository]}
    push = {"public": True, "type": "PushEvent", "repo": {"name": "broamstuck-cybr/example"},
            "payload": {"head": "a"*40, "ref": "do-not-copy"},
            "created_at": "2024-01-01T00:00:00Z"}

    def test_only_verified_public_pushes(self):
        feed = [dict(self.push, public=False),
                dict(self.push, repo={"name": "broamstuck-cybr/not-in-catalog"}),
                dict(self.push, payload={"head": "0"*40}),
                dict(self.push, payload={"head": "not-a-sha"}),
                self.push,
                dict(self.push, payload={"commits": [{"sha": "b"*40, "message": "do-not-copy"}]})]
        with patch.object(generate, "request_json", return_value=feed) as api:
            result = generate.collect_events(self.catalog)
            self.assertEqual([r["sha"] for r in result], ["aaaaaaa", "bbbbbbb"])
            self.assertNotIn("do-not-copy", json.dumps(result))
            self.assertNotIn("not-in-catalog", json.dumps(result))
            self.assertEqual(api.call_count, 1)
            self.assertIn("/events/public?", api.call_args.args[0])

    def test_missing_or_private_inventory(self):
        with patch.object(generate, "request_json") as api:
            for value in [None, {}, {**self.catalog, "nodes": [dict(self.repository, visibility="PRIVATE")]}]:
                self.assertEqual(generate.collect_events(value), [])
            api.assert_not_called()
