import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "collector"))
from doe_triage import candidates, select

class DOETriageTest(unittest.TestCase):
    def test_candidates_page_refs(self):
        r = candidates(["PROJETO DE LEI e VOTAÇÃO NOMINAL", "Portaria de expediente", "", "ATA DA\nSESSÃO"])
        self.assertEqual(r["pages"], 4)
        self.assertEqual(r["blank_text_pages"], [3])
        self.assertEqual([x["page"] for x in r["candidate_pages"]], [1,4])
    def test_no_inference_from_generic_words(self):
        self.assertEqual(candidates(["o vereador presidente assinou portaria"])["candidate_pages"], [])
    def test_formal_leave_language(self):
        self.assertEqual(candidates(['LICENÇA à Excelentíssima Sra. Vereadora'])['candidate_pages'][0]['tags'], ['licenca_vereador'])
    def test_numbered_indication(self):
        self.assertEqual(candidates(["Indicação nº 123/2026"])["candidate_pages"][0]["tags"], ["indicacao_numerada"])
    def test_date_selection(self):
        items = [{"date": "2025-08-12"}, {"date":"2026-03-12"}, {"date":"2026-01-01"}]
        self.assertEqual(len(select({"indexes":[{"entries":items}]})), 2)
    def test_missing_window(self):
        with self.assertRaises(ValueError):
            select({"indexes":[{"entries":[]}]})
