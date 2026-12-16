import unittest
from collector.payroll_history import audit_csv, parse_competence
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
