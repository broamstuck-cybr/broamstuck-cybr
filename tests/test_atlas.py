"""Offline regression checks. Run: python3 -m unittest discover -s tests"""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import io
import json
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import atlas


def row(name="test-example", **fields):
    return dict({"name": name, "visibility": "PUBLIC", "owner": {"login": atlas.OWNER},
                 "diskUsage": 976563, "stargazerCount": 3, "isFork": False,
                 "createdAt": "2024-01-24T06:00:00Z"}, **fields)


def catalog(*rows):
    return {"totalCount": len(rows), "nodes": list(rows)}


class TestAtlas(unittest.TestCase):
    today = date(2024, 3, 31)

    def test_forks_and_unit(self):
        data = atlas.snapshot(catalog(row(), row("fork", isFork=True, stargazerCount=7,
                                                 createdAt="2024-03-01T23:50:00Z")), self.today)
        self.assertEqual((data["count"], data["stars"], data["forks"]), (2, 10, 1))
        self.assertEqual(atlas.size_label(data["kib"]), "2.00 GB")
        self.assertEqual([n for _, n, _ in atlas.series(data, 5)], [1, 1, 2])

    def test_private_partial_or_unknown_rejected(self):
        rows = [row(visibility="PRIVATE"), row(owner={"login": "other"}),
                row(visibility=None), row(diskUsage=None), row(isFork="false"),
                row(stargazerCount=-1), row(createdAt="2099-01-01T00:00:00Z")]
        for payload in [catalog(r) for r in rows] + [catalog(), catalog(row(), row()),
                                                     {"nodes": [row()], "totalCount": 5}]:
            with self.assertRaises(ValueError):
                atlas.snapshot(payload, self.today)

    def test_last_good_snapshot_on_errors(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp)
            self.assertTrue(atlas.refresh_safely(catalog(row()), target))
            before = {p.name: p.read_bytes() for p in target.iterdir()}
            self.assertEqual(set(before), {"atlas.svg", "atlas-pocket.svg"})
            with patch("atlas.public_listing", side_effect=OSError("rate-limit")):
                self.assertFalse(atlas.refresh_safely(None, target))
            self.assertFalse(atlas.refresh_safely(catalog(row(visibility="PRIVATE")), target))
            self.assertFalse(atlas.refresh_safely({"totalCount": 10, "nodes": [row()]}, target))
            self.assertEqual(before, {p.name: p.read_bytes() for p in target.iterdir()})

    def test_static_svg(self):
        data = atlas.snapshot(catalog(row(diskUsage=1)), self.today)
        for narrow in (True, False):
            xml = atlas.render(data, narrow)
            self.assertNotIn("test-example", xml)
            self.assertIn("&lt;0.01 GB", xml)
            svg = ET.fromstring(xml)
            self.assertTrue(svg.find("{*}desc").text)
            for node in svg.iter():
                self.assertNotIn(node.tag.split("}")[-1], {"script", "image", "foreignObject", "style"})
                self.assertFalse(any(attr.lower().startswith("on") or "href" in attr for attr in node.attrib))

    def test_rest_pagination_and_privacy(self):
        rows = [dict(name=f"test-{i}", size=1, language=None, private=False,
                     visibility="public", fork=False, created_at="2024-01-01T00:00:00Z",
                     owner={"login": atlas.OWNER}, stargazers_count=0) for i in range(102)]
        file = lambda records: io.BytesIO(json.dumps(records).encode())
        with patch("urllib.request.urlopen", side_effect=[file(rows[:100]), file(rows[100:])]):
            data = atlas.snapshot(atlas.public_listing(), self.today)
            self.assertEqual(data["count"], 102)
        rows[-1]["private"] = True
        with patch("urllib.request.urlopen", return_value=file(rows[-1:])):
            with self.assertRaises(ValueError):
                atlas.public_listing()
