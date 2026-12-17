import json
import tempfile
import unittest
from pathlib import Path
from collector.news_monitor import signals,inventory
class NewsMonitorTest(unittest.TestCase):
    def test_number_signals(self):
        ids,tags=signals("<p>Projeto de Lei Complementar nº 007/2026 e Projeto de Lei 197/25. Requerimento de Apoio nº 01/2026. <script>PL 999/2026</script></p>")
        self.assertEqual(ids,["PL-197-2025","PLC-007-2026","REQ-APOIO-001-2026"])
        self.assertIn("requerimento",tags)
    def test_manifestation_not_number(self):
        self.assertEqual(signals("A vereadora sugeriu requerimento")[0],[])
    def test_inventory_candidate_only(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/"data").mkdir()
            for n in ("legislative-news-evidence-2026.json","legislative-news-notes.json"):
                (root/"data"/n).write_text(json.dumps({"records":[]}))
            post={"id":1,"date":"2026-10-06T12:00:00","modified":"2026-10-06T12:00:00","link":"https://camarateresopolis.com.br/noticia/","title":{"rendered":"Projeto de Lei 010/2026"},"content":{"rendered":"<p>Texto que não deve ser copiado.</p>"}}
            d=inventory(root,fetch=lambda n:([post],1,1,"a"*64),delay=0)
            self.assertEqual(d["posts"],1)
            self.assertEqual(d["candidate_posts"][0]["candidate_ids"],["PL-010-2026"])
            self.assertNotIn("Texto que não deve ser copiado",json.dumps(d))
            with self.assertRaises(ValueError):inventory(root,fetch=lambda n:([post],2,1,"a"*64),delay=0)
