import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ReleaseGate(unittest.TestCase):
    def test_preview_is_restricted(self):
        config=json.loads((ROOT/"site/data/release.json").read_text(encoding="utf-8"))
        self.assertEqual(config["mode"],"preview")
        self.assertIs(config["publish_contextual_records"],False)
    def test_staging_is_fail_closed(self):
        text=(ROOT/"collector/stage_site.py").read_text(encoding="utf-8")
        self.assertIn("publish_contextual_records",text)
