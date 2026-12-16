import unittest
from collector.payroll_history import audit_csv, audit_year, parse_competence
HEAD="Referência;Nome;Cargo;Divisão;Salario Base;Matrícula\n"
BASE="Folha Mensal - Janeiro;Pessoa Teste;VEREADOR;CÂMARA MUNICIPAL DE TERESÓPOLIS;9.019,00;1\n"
OTHER="Folha Complementar - Janeiro;Pessoa Teste;VEREADOR;CÂMARA MUNICIPAL DE TERESÓPOLIS;50,00;1\n"
VISIBLE=[["Folha Mensal - Janeiro","Pessoa Teste","VEREADOR","CÂMARA MUNICIPAL DE TERESÓPOLIS"]]
class HistoryTest(unittest.TestCase):
    def test_historical_subset(self):
        r=audit_csv((HEAD+BASE+OTHER).encode("cp1252"),"2025-01",VISIBLE,2)
        self.assertEqual(r["base_total_cents"],901900)
        self.assertEqual(r["monthly_records"],1)
        self.assertFalse(r["validated_for_publication"])
        self.assertNotIn("Pessoa Teste",str(r))
    def test_pager_mismatch(self):
        with self.assertRaises(ValueError):
            audit_csv((HEAD+BASE).encode(),"2025-01",VISIBLE,2)
    def test_reference_missing(self):
        with self.assertRaises(ValueError):
            audit_csv((HEAD+BASE).encode(),"2025-02",VISIBLE,1)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            audit_csv((HEAD+BASE+BASE).encode(),"2025-01",VISIBLE,2)
    def test_bad_period(self):
        with self.assertRaises(ValueError):
            parse_competence("2024-12")
    def test_wrong_grid(self):
        with self.assertRaises(ValueError):
            audit_csv((HEAD+BASE).encode(),"2025-01",[["Folha Mensal - Janeiro","Outra","VEREADOR","CÂMARA MUNICIPAL DE TERESÓPOLIS"]],1)

    def test_annual_reports_gaps(self):
        r=audit_year((HEAD+BASE+OTHER).encode(),"2025",VISIBLE,2)
        self.assertEqual(r["covered_months"],1)
        self.assertEqual(r["partial_base_total_cents"],901900)
        self.assertIsNone(r["monthly_reports"][1]["base_total_cents"])
        self.assertFalse(r["validated_for_publication"])
    def test_similar_cargo_excluded_even_if_visible(self):
        extra="Folha Mensal - Janeiro;Pessoa Outra;ASSESSOR DE VEREADOR;CÂMARA MUNICIPAL DE TERESÓPOLIS;;2\n"
        visible=VISIBLE+[["Folha Mensal - Janeiro","Pessoa Outra","ASSESSOR DE VEREADOR","CÂMARA MUNICIPAL DE TERESÓPOLIS"]]
        r=audit_csv((HEAD+BASE+extra).encode(),"2025-01",visible,2)
        self.assertEqual(r["monthly_records"],1)
        self.assertEqual(r["visible_rows_matched"],2)
