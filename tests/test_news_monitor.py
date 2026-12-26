import json
import tempfile
import unittest
from pathlib import Path
from collector.news_monitor import signals,inventory
class NewsMonitorTest(unittest.TestCase):
    def fixture_sources(self,root):
        (root/"data/legislative-evidence.json").write_text('{"records":[]}')
        (root/"data/session-evidence-2025-01-21.json").write_text('{"items":[]}')
        (root/"data/mandate-evidence.json").write_text('{"events":[]}')
    def test_number_signals(self):
        ids,tags=signals("<p>Projeto de Lei Complementar nº 007/2026 e Projeto de Lei 197/25. Requerimento de Apoio nº 01/2026. <script>PL 999/2026</script></p>")
        self.assertEqual(ids,["PL-197-2025","PLC-007-2026","REQ-APOIO-001-2026"])
        self.assertIn("requerimento",tags)
    def test_manifestation_not_number(self):
        self.assertEqual(signals("A vereadora sugeriu requerimento")[0],[])
    def test_inventory_candidate_only(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/"data").mkdir();self.fixture_sources(root)
            for n in ("legislative-news-evidence-2026.json","legislative-news-notes.json"):
                (root/"data"/n).write_text(json.dumps({"records":[]}))
            post={"id":1,"date":"2026-10-06T12:00:00","modified":"2026-10-06T12:00:00","link":"https://camarateresopolis.com.br/noticia/","title":{"rendered":"Projeto de Lei 010/2026"},"content":{"rendered":"<p>Texto que não deve ser copiado.</p>"}}
            d=inventory(root,fetch=lambda n:([post],1,1,"a"*64),delay=0)
            self.assertEqual(d["posts"],1)
            self.assertEqual(d["candidate_posts"][0]["candidate_ids"],["PL-010-2026"])
            self.assertNotIn("Texto que não deve ser copiado",json.dumps(d))
            with self.assertRaises(ValueError):inventory(root,fetch=lambda n:([post],2,1,"a"*64),delay=0)
    def test_followup_not_flagged_as_unknown_number(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/"data").mkdir();self.fixture_sources(root)
            first="https://camarateresopolis.com.br/primeira/"
            second="https://camarateresopolis.com.br/segunda/"
            (root/"data/legislative-news-evidence-2026.json").write_text(json.dumps({"records":[{"id":"PL-022-2026","source":first,"followups":[{"source":second}]}]}))
            (root/"data/legislative-news-notes.json").write_text('{"records":[]}')
            post={"id":1,"date":"2026-03-24T12:00:00","modified":"2026-03-24T12:00:00","link":second,"title":{"rendered":"PL 022/2026"},"content":{"rendered":"PL 023/2026"}}
            d=inventory(root,fetch=lambda n:([post],1,1,"a"*64),delay=0)
            r=d["candidate_posts"][0]
            self.assertTrue(r["reviewed_source"])
            self.assertEqual(r["unreviewed_number_signals"],["PL-023-2026"])

    def test_session_reference_not_repeated_in_queue(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/"data").mkdir();self.fixture_sources(root)
            for n in ("legislative-news-evidence-2026.json","legislative-news-notes.json"):
                (root/"data"/n).write_text('{"records":[]}')
            source="https://camarateresopolis.com.br/sessao/"
            (root/"data/session-evidence-2025-01-21.json").write_text(json.dumps({"news":source,"convocation_news":"https://camarateresopolis.com.br/convocacao/","items":[{"id":"PR-001-2025"}]}))
            post={"id":1,"date":"2025-01-21T12:00:00","modified":"2025-01-21T12:00:00","link":source,"title":{"rendered":"PR-001/2025"},"content":{"rendered":"PL 023/2025"}}
            result=inventory(root,fetch=lambda n:([post],1,1,"a"*64),delay=0)["candidate_posts"][0]
            self.assertTrue(result["reviewed_source"])
            self.assertEqual(result["unreviewed_number_signals"],["PL-023-2025"])
