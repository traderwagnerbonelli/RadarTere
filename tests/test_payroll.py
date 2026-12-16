import unittest
from collector.payroll import ingest, aggregate, parse_amount
RAW = ("Referência;Nome;Cargo;Divisão;Salario Base;Matrícula\nFolha Mensal - Novembro;Pessoa Teste;VEREADOR;CÂMARA MUNICIPAL DE TERESÓPOLIS;9.019,00;1\n").encode()
class PayrollTest(unittest.TestCase):
    def test_reconcile(self):
        x = ingest(RAW,"2026-11",1,901900)
        self.assertEqual(aggregate([x])["total_cents"],901900)
    def test_reject_partial(self):
        with self.assertRaises(ValueError):
            ingest(RAW,"2026-11",21,18939900)
    def test_reject_duplicate(self):
        x = ingest(RAW,"2026-11",1,901900)
        with self.assertRaises(ValueError):
            aggregate([x,x])
    def test_exact_cents(self):
        self.assertEqual(parse_amount("189.399,00"),18939900)

    def test_full_export_excludes_other_references(self):
        raw=RAW+("Folha Complementar - Novembro;Pessoa Teste;VEREADOR;CÂMARA MUNICIPAL DE TERESÓPOLIS;9.019,00;1\nFolha Mensal - Novembro;Pessoa Outra;ASSESSOR;CÂMARA MUNICIPAL DE TERESÓPOLIS;9.019,00;2\n").encode()
        x=ingest(raw,"2026-11",1,901900)
        self.assertEqual(x["excluded_rows"],{"other_cargo":1,"other_reference":1})
        self.assertEqual(x["total_cents"],901900)
    def test_no_expected_reference(self):
        with self.assertRaises(ValueError):
            ingest(RAW,"2026-10",1,901900)
    def test_wrong_monthly_division(self):
        with self.assertRaises(ValueError):
            ingest(RAW.replace("CÂMARA MUNICIPAL DE TERESÓPOLIS".encode(),b"OUTRA ENTIDADE"),"2026-11",1,901900)
