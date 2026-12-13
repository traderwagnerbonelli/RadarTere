import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PreviewTest(unittest.TestCase):
    def test_sample_sync(self):
        self.assertEqual(json.loads((ROOT/'data/sample.json').read_text()),json.loads((ROOT/'site/data/propostas.json').read_text()))
    def test_pages_exist(self):
        for name in ('index.html','vereadores.html','propostas.html','transparencia.html','style.css','propostas.js'):
            self.assertTrue((ROOT/'site'/name).is_file(),name)
