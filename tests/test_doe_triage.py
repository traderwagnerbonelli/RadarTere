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

    def test_interval_inclusive_and_ordered(self):
        inventory={"indexes":[{"entries":[{"date":"2025-03-31"},{"date":"2025-04-01"},{"date":"2025-01-01"}]}]}
        self.assertEqual([x["date"] for x in select(inventory,"2025-01-01","2025-03-31")], ["2025-01-01","2025-03-31"])

    def test_invalid_interval(self):
        for start,end in [("2024-01-01","2025-01-01"),("2025-03-01","2025-01-01"),("2025-01-01",None)]:
            with self.assertRaises(ValueError):
                select({"indexes":[]},start,end)

    def test_return_language_is_candidate(self):
        self.assertIn("retorno_mandato", candidates(["Retorno ao exercício do mandato"])["candidate_pages"][0]["tags"])

    def test_stop_without_retry_on_forbidden(self):
        from unittest.mock import patch
        from urllib.error import HTTPError
        from doe_triage import scan, summarize
        items=[{"date":"2025-01-01","edition":1},{"date":"2025-01-02","edition":2}]
        error=HTTPError("https://camarateresopolis.com.br/doc.pdf",403,"Forbidden",None,None)
        with patch("doe_triage.inspect",side_effect=error) as inspect:
            results,failures=scan(items,delay=0)
        self.assertEqual(inspect.call_count,1)
        self.assertEqual(summarize(items,results,failures)["not_attempted"],1)
        self.assertFalse(summarize(items,results,failures)["complete"])

    def test_summary_does_not_count_tags_as_acts(self):
        from doe_triage import summarize
        r=candidates(["Projeto de lei e votação nominal",""])
        s=summarize([{}],[r],[])
        self.assertEqual(s["candidate_pages"],1)
        self.assertEqual(s["blank_text_pages"],1)
        self.assertEqual(sum(s["tags"].values()),2)
        self.assertTrue(s["complete"])
