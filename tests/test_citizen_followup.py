import copy
import unittest
from collector.citizen_followup import group_recurrences
from collector.preview_projection import project

class CitizenFollowupTest(unittest.TestCase):
    def test_aggregate_is_not_payment(self):
        b=project()["parliamentary_base"]
        self.assertEqual((b["total_cents"],b["competences"]),(435407257,23))
        self.assertEqual(b["missing"],["2025-01"])
        self.assertFalse(b["independent_audit"])
        self.assertNotIn("paid_cents",b)
        self.assertIn("Não comprova pagamento efetivo",b["scope"])

    def test_monthly_reference_is_a_mean_not_nominal_pay(self):
        ref=project()["parliamentary_base"]["monthly_reference"]
        self.assertEqual((ref["competence"],ref["records"],ref["total_cents"],ref["mean_cents"]),("2026-12",21,18939900,901900))
        self.assertIn("não é valor individual",ref["scope"])
        self.assertNotIn("person_id",ref)

    def test_real_cases_are_not_recurrences(self):
        f=project()["citizen_followup"]
        self.assertEqual(len(f["cases"]),3)
        self.assertEqual(f["recurrences"],[])
        self.assertTrue(all(r["formal_id"] is None for r in f["cases"]))
        self.assertIsNone(f["contacts"]["fabinho-file"]["email"])
        self.assertTrue(all(r["source"].startswith("https://camarateresopolis.com.br/vereador/") for r in f["contacts"].values()))

    def setUp(self):
        self.a={"formal_id":"SYNTHETIC-1","street":"Rua Exemplo","locality":"Bairro Exemplo","topic":"Poda","date":"2025-01-01","primary_evidence":True,"source":"https://camarateresopolis.com.br/synthetic-only/"}
        self.b=dict(self.a,formal_id="SYNTHETIC-2",date="2025-02-01")

    def test_distinct_records_and_dates(self):
        self.assertEqual(group_recurrences([self.a,self.b])[0]["count"],2)
        self.assertEqual(group_recurrences([self.a,copy.deepcopy(self.a)]),[])
        self.assertEqual(group_recurrences([self.a,dict(self.b,date=self.a["date"])]),[])

    def test_no_group_with_different_topic_or_locality(self):
        self.assertEqual(group_recurrences([self.a,dict(self.b,topic="Asfalto")]),[])
        self.assertEqual(group_recurrences([self.a,dict(self.b,locality="Outro")]),[])

    def test_not_by_news_or_missing_street(self):
        self.assertEqual(group_recurrences([self.a,dict(self.b,primary_evidence=False)]),[])
        self.assertEqual(group_recurrences([self.a,dict(self.b,street=None)]),[])
        self.assertEqual(group_recurrences([self.a,dict(self.b,source="https://example.com/")]),[])

    def test_conflicting_id_fails_closed(self):
        with self.assertRaises(ValueError):
            group_recurrences([self.a,dict(self.b,formal_id=self.a["formal_id"])])
