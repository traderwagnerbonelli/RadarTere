import unittest
from collector.payroll_identity import audit_identity
C={"source":"official","sha256":"synthetic","records":[{"status":"exact_candidate_match","legal_name":"Pessoa Teste","profile_url":"profile-a"}]}
def row(n="Pessoa Teste",k="1"):
    return {"employee_key":k,"name":n,"base_cents":10}
def snapshot(month,*records):
    return {"competence":month,"records":records}
class PayrollIdentityTest(unittest.TestCase):
    def test_exact_match_no_disclosure(self):
        r=audit_identity([snapshot("2025-02",row("PESSOA TESTE"))],C)
        self.assertEqual(r["monthly_identity_coverage"][0]["exact_candidate_name_matches"],1)
        self.assertNotIn("Pessoa Teste",str(r))
        self.assertFalse(r["tenure_audit_complete"])
        self.assertFalse(r["validated_for_publication"])
    def test_partial_name_is_not_match(self):
        r=audit_identity([snapshot("2025-02",row("Pessoa"))],C)
        self.assertEqual(r["monthly_identity_coverage"][0]["unmatched"],1)
    def test_same_person_two_registrations_same_month(self):
        r=audit_identity([snapshot("2025-02",row(),row(k="2"))],C)
        self.assertEqual(r["monthly_identity_coverage"][0]["ambiguous"],2)
    def test_conflicting_registration(self):
        r=audit_identity([snapshot("2025-02",row()),snapshot("2025-03",row("Outra Pessoa"))],C)
        self.assertEqual(r["registrations_with_name_conflict"],1)
        self.assertEqual(r["monthly_identity_coverage"][0]["ambiguous"],1)
    def test_ambiguous_candidate(self):
        cand={**C,"records":C["records"]+[{**C["records"][0],"profile_url":"profile-b"}]}
        r=audit_identity([snapshot("2025-02",row())],cand)
        self.assertEqual(r["monthly_identity_coverage"][0]["ambiguous"],1)
    def test_official_variant(self):
        cand={**C,"records":[{**C["records"][0],"official_name_variants":[{"name":"Pessoa Teste da Silva","source":"profile-a"}]}]}
        r=audit_identity([snapshot("2025-02",row("Pessoa Teste da Silva"))],cand)
        self.assertEqual(r["matched_distinct_profiles"],1)
    def test_unrelated_variant_source_rejected(self):
        cand={**C,"records":[{**C["records"][0],"official_name_variants":[{"name":"Pessoa Teste da Silva","source":"unrelated"}]}]}
        r=audit_identity([snapshot("2025-02",row("Pessoa Teste da Silva"))],cand)
        self.assertEqual(r["matched_distinct_profiles"],0)
