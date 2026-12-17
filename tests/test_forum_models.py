"""Validate the art data shared by README SVG render and interactive 360° stages."""
import json
import math
import re
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_forum_models import campus, lineage, workbench


class ForumModelsTests(unittest.TestCase):
    def test_live_bundle_matches_source_and_readme(self):
        readme = (ROOT/"assets/models_3d.json").read_bytes()
        docs = (ROOT/"docs/assets/models_3d.json").read_bytes()
        self.assertEqual(readme, docs)
        models = json.loads(docs)
        self.assertEqual(models, {"v3":workbench(), "v2":lineage(), "v1":campus()})
        self.assertTrue(models["v2"]["transit"])
        for key, model in models.items():
            with self.subTest(key=key):
                self.assertTrue(150 <= len(model["faces"]) <= 930)
                self.assertEqual({f["part"] for f in model["faces"]}, {0,1,2,3})
                for face in model["faces"]:
                    pts = face["pts"]
                    self.assertGreaterEqual(len(set(map(tuple,pts))), 3)
                    self.assertTrue(all(len(pt)==3 and all(math.isfinite(v) for v in pt) for pt in pts))
                    for attr in ("fill", "stroke"):
                        self.assertRegex(face[attr], r"^#[0-9a-f]{6}$")
                    self.assertTrue(0 < face["alpha"] <= 1)
                for line in model["lines"]:
                    self.assertNotEqual(line["p0"], line["p1"])
                    self.assertRegex(line["stroke"], r"^#[0-9a-f]{6}$")
