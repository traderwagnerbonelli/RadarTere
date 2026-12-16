import json
import tempfile
import unittest
from pathlib import Path
from collector.preview_projection import project
from collector.stage_site import stage

class PreviewProjectionTest(unittest.TestCase):
    def test_dossier_scope(self):
        data=project()
        self.assertEqual(len(data["dossiers"]),1)
        d=data["dossiers"][0]
        self.assertEqual({a["id"] for a in d["authors"]},{"rangel","erika-marra"})
        self.assertEqual(len(d["localities"]),5)
        self.assertIn("não pedidos",d["limit"])
        self.assertNotIn("vote",d)
        self.assertNotIn("attendance",d)
        self.assertNotIn("legal_name",json.dumps(data))
    def test_scope_and_counts(self):
        data=project()
        self.assertEqual(len(data["mandate_events"]),5)
        self.assertEqual(len(data["geo"]["labels"]),97)
        self.assertEqual(sum(len(y["months"]) for y in data["payroll"]["years"]),22)
        self.assertEqual(sum(y["rows"] for y in data["payroll"]["years"]),462)
        self.assertNotIn("salary",json.dumps(data))
    def test_stage_keeps_original_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"preview"
            stage(dest)
            self.assertTrue((dest/"data/preview-evidence.json").exists())
            for name in ("propostas.json","bairros.json"):
                self.assertEqual(json.loads((dest/"data"/name).read_text())["records"],[])
