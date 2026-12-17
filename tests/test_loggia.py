# SPDX-License-Identifier: MIT
"""Offline regression gates for the responsive code ledger."""
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from loggia import loggia, panes, safe_rows, share


def panel(records=None, allow=()):
    return ET.fromstring("<svg>" + "".join(loggia(
        [("HTML", 210), ("Shell", 1)], {"HTML": 9, "Shell": 2}, {}, 1500,
        "1.5 kB", "3.50 GB", 12, 8, 13, records, allow, "2026-12-16", "2026-12-17",
    )) + "</svg>")


def luminance(hex_color):
    components = (int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5))
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in components]
    return sum(a * b for a, b in zip(linear, (.2126, .7152, .0722)))


class LoggiaTests(unittest.TestCase):
    def test_glass_has_no_truncated_or_inflated_shares(self):
        self.assertEqual(share(0, 0), "—")
        self.assertEqual(share(0, 2), "0.0%")
        self.assertEqual(share(1, 1500), "<0.1%")
        total, items = panes([("HTML", 60), ("Go", 50)], 170)
        self.assertEqual(total, 170)
        self.assertEqual(items[-1][2], 110)
        for ribbon, width in zip(panel().findall(".//g[@class='source-ribbon']"), [416, 660]):
            runs = [float(r.get("width")) for r in ribbon.findall("rect")]
            self.assertEqual(len(runs), 3)
            self.assertAlmostEqual(sum(runs), width, places=5)
            self.assertAlmostEqual(runs[1], width / 1500, places=5)

    def test_only_sanitized_records_in_current_catalog(self):
        row = dict(sha="aaabab1", day="2026-12-14", time="04:15",
                   repo="example", message="Public push", url="not-for-display")
        feed = [None, row, {**row, "repo": "outside-catalog"}, {**row, "sha": "not-hash"},
                {**row, "time": "99:77"}, {**row, "message": "never-display-subject"}]
        self.assertEqual(list(safe_rows(feed, [])), [])
        self.assertEqual(list(safe_rows(feed, ["example"])), [("14 Dec", "04:15", "example", "aaabab1")])
        svg = ET.tostring(panel(feed, ["example"]), encoding="unicode")
        self.assertNotRegex(svg, "outside-catalog|never-display-subject|not-hash|not-for-display|99:77")

    def test_static_in_both_layouts(self):
        scene = panel()
        self.assertIn("16 Dec 2026", scene.find("desc").text)
        self.assertIn("17 Dec 2026", scene.find("desc").text)
        self.assertIn("max-width:700px", scene.find("style").text)
        self.assertNotRegex(ET.tostring(scene, encoding="unicode"),
                            r"<(?:animate|image|script|foreignObject)|href=|https?://")
        # Check against the brightest in-panel background (top of loggia-ink).
        bg = luminance("#10233c")
        for item in scene.iter("text"):
            self.assertGreaterEqual((luminance(item.get("fill")) + .05) / (bg + .05), 4.5)
