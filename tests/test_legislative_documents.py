import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"collector"))
from legislative_documents import parse_links, check_draft, ROOT

SOURCE="https://camarateresopolis.com.br/noticia/"
class LegislativeDocumentsTest(unittest.TestCase):
    def test_links_only_official_pdfs(self):
        html='<a href="/wp-content/uploads/a.pdf#page=2">Projeto <b>1</b></a><a href="https://example.com/a.pdf">fora</a><a href="/a.jpg">img</a><a href="/wp-content/uploads/a.pdf">Outro</a>'
        r=parse_links(html,SOURCE)
        self.assertEqual(r,[{"url":"https://camarateresopolis.com.br/wp-content/uploads/a.pdf","labels":["Outro","Projeto 1"]}])
    def test_number_blank_is_preserved(self):
        r=json.loads((ROOT/"data/legislative-evidence.json").read_text())["records"][0]
        pages=["PROJETO DE LEI Nº ___/2025 Polos Gastronômicos " + " ".join(x["group"] for x in r["localities"]),"","",""," ".join(x["legal_name"] for x in r["authors"])]
        self.assertTrue(check_draft(r,pages)["draft_header_confirmed"])
        pages[0]=pages[0].replace("___","197")
        with self.assertRaises(ValueError):
            check_draft(r,pages)
    def test_missing_author_fails(self):
        r=json.loads((ROOT/"data/legislative-evidence.json").read_text())["records"][0]
        pages=["PROJETO DE LEI Nº ___/2025 Polos Gastronômicos " + " ".join(x["group"] for x in r["localities"]),"","","",r["authors"][0]["legal_name"]]
        with self.assertRaises(ValueError):
            check_draft(r,pages)
    def test_no_implicit_votes_law_or_presence(self):
        r=json.loads((ROOT/"data/legislative-evidence.json").read_text())
        self.assertFalse(r["validated_for_publication"])
        for row in r["records"]:
            self.assertIsNone(row["vote"])
            self.assertIsNone(row["attendance"])
            self.assertIsNone(row["law_in_force"])
