import copy
import unittest
from collector.doe_update import additions, merge, validate, RUN_PREFIX

U="https://camarateresopolis.com.br/"
def entry(day,n):
    return {"date":day,"edition":n,"kind":"regular","url":U+f"doc{n}.pdf"}

def catalog(entries,rid):
    return {"entries":entries,"retrieved_at":"2026-12-17T20:00:00+00:00","run":RUN_PREFIX+rid,
            "indexes":[{"year":2026,"url":U+"diario-oficial-2026/","sha256":"b"*64,"count":len(entries)}]}
def report(item):
    return dict(item,sha256="c"*64,final_url=item["url"],pages=2,blank_text_pages=[],candidate_pages=[{"page":1,"tags":["projeto_de_lei"]}])

class DoeUpdateTest(unittest.TestCase):
    def setUp(self):
        self.e1=entry("2026-12-08",77); self.e2=entry("2026-12-16",78)
        self.old=catalog([self.e1],"49818991862")
        self.cov={"documents":1,"pages":1,"candidate_pages":0,
                  "runs":[{"start":"2026-12-08","end":"2026-12-08","run":RUN_PREFIX+"1","documents":1,"pages":1,"candidate_pages":0}],
                  "entries":{self.e1["url"]:{"sha256":"a"*64,"pages":1,"run":"1"}}}
        self.new=catalog([self.e2,self.e1],"2")
    def test_append_only(self):
        cat,cov=merge(self.old,self.cov,self.new,[report(self.e2)])
        self.assertEqual(validate(cat,cov)["documents"],2)
        self.assertEqual(cov["pages"],3)
        self.assertEqual(cov["candidate_pages"],1)
        self.assertEqual(cov["entries"][self.e1["url"]],self.cov["entries"][self.e1["url"]])
        self.assertEqual(self.cov["documents"],1)
        self.assertNotIn("candidate_pages",cov["entries"][self.e2["url"]])
    def test_no_new(self):
        self.assertEqual(merge(self.old,self.cov,self.old,[]),(self.old,self.cov))
    def test_removal_or_changed_url(self):
        for c in (catalog([self.e2],"2"),catalog([dict(self.e1,url=U+"revision.pdf"),self.e2],"2")):
            with self.assertRaises(ValueError):additions(self.old,c)
    def test_no_pdf_or_blank_or_changed_metadata(self):
        for r in ([],[dict(report(self.e2),blank_text_pages=[1])],[dict(report(self.e2),edition=79)],[dict(report(self.e2),final_url="https://other.example/file.pdf")]):
            with self.assertRaises(ValueError):merge(self.old,self.cov,self.new,r)
        self.assertEqual(self.cov["documents"],1)
    def test_invalid_coverage(self):
        bad=copy.deepcopy(self.cov);bad["pages"]=2
        with self.assertRaises(ValueError):validate(self.old,bad)
        bad=copy.deepcopy(self.cov);bad["entries"][self.e1["url"]]["sha256"]="invalid"
        with self.assertRaises(ValueError):validate(self.old,bad)
