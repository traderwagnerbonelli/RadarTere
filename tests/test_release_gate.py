import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from collector import stage_site

ROOT=Path(__file__).resolve().parents[1]

class ReleaseGate(unittest.TestCase):
    def test_preview_is_restricted(self):
        config=json.loads((ROOT/"site/data/release.json").read_text(encoding="utf-8"))
        self.assertEqual(config["mode"],"preview")
        self.assertIs(config["publish_contextual_records"],False)

    def test_staged_records_are_empty_and_source_unchanged(self):
        names=("propostas.json","bairros.json")
        before={name:(ROOT/"site/data"/name).read_bytes() for name in names}
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"preview"
            stage_site.stage(dest)
            for name in names:
                data=json.loads((dest/"data"/name).read_text(encoding="utf-8"))
                self.assertEqual(data["records"],[])
                self.assertIn("não equivale a zero",data["coverage"])
                self.assertEqual((ROOT/"site/data"/name).read_bytes(),before[name])

    def test_unapproved_config_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            shutil.copytree(ROOT/"site",root/"site")
            for config in ({"mode":"production","publish_contextual_records":False},{"mode":"preview","publish_contextual_records":True},{"mode":"preview"}):
                (root/"site/data/release.json").write_text(json.dumps(config),encoding="utf-8")
                with patch.object(stage_site,"ROOT",root):
                    with self.assertRaises(ValueError):
                        stage_site.stage(root/"output")
                self.assertFalse((root/"output").exists())

    def test_existing_destination_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                stage_site.stage(tmp)
