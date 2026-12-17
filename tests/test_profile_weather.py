# SPDX-License-Identifier: MIT
"""Run with: python3 -m unittest discover -s tests -p test_profile_weather.py"""
import re
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from scripts.profile_weather import FOCUS, MOODS, observatory_catalog, weather_layer, weather_plate


class PaperMoon(unittest.TestCase):
    def check_safe(self, xml):
        tree = ET.fromstring(xml)
        self.assertNotRegex(xml.lower(), r'<(?:image|script|foreignobject|animate|iframe|filter)|\bon\w+=|@import|https:|href="(?!#)|url\((?!#)')
        ids = [n.get("id") for n in tree.iter() if "id" in n.attrib]
        self.assertEqual(len(ids), len(set(ids)))
        refs = re.findall(r'(?:href="#|url\(#)([-\w]+)', xml)
        self.assertFalse(set(refs) - set(ids))

    def test_standalone(self):
        self.assertEqual(len(MOODS), 10)
        self.assertEqual(set(FOCUS), set(MOODS))
        self.assertEqual(set(m.meteor for m in MOODS.values()), {"teal", "ember", "ink"})
        self.assertEqual(len(set(weather_plate(k) for k in MOODS)), 10)
        for key, mood in MOODS.items():
            with self.subTest(key=key):
                xml = weather_plate(key)
                self.check_safe(xml)
                self.assertLess(len(xml.encode()), 10240)
                self.assertEqual(weather_plate(key), xml)
                self.assertIn(mood.title, xml)
                self.assertIn(mood.note, xml)
                self.assertIn("@media (prefers-reduced-motion:no-preference)", xml)
                self.assertEqual(xml.count("@keyframes"), 3)
                self.assertNotIn("<style>", weather_plate(key, animate=False))
                self.assertLessEqual(FOCUS[key], 100)
                self.assertGreaterEqual(FOCUS[key], 0)

    def test_current_committed_stills(self):
        docs = Path(__file__).resolve().parents[1] / "docs"
        folder = docs / "assets" / "weather"
        self.assertEqual({p.stem for p in folder.iterdir()}, set(MOODS))
        self.assertEqual((docs / "weather-catalog.js").read_text(encoding="utf-8"), observatory_catalog())
        for key in MOODS:
            plate = (folder / (key + ".svg")).read_text(encoding="utf-8")
            self.assertEqual(plate, weather_plate(key, animate=False))

    def test_single_active_motion(self):
        for key in ("mat", "core", "vg3", "ff1", "ff2", "ff3"):
            with self.subTest(key=key):
                layer = "".join(weather_layer(key))
                self.check_safe(layer)
                self.assertIn('pointer-events="none"', layer)
                self.assertEqual("@keyframes" in layer, key == "mat")
        with self.assertRaises(ValueError):
            weather_layer('outside')
        with self.assertRaises(KeyError):
            weather_plate('not-a-key')


if __name__ == "__main__":
    unittest.main()
