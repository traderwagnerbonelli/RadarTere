import unittest
from collector.payroll_pilot import inspect_export, inspect_csv

def row(name="Pessoa Teste",cargo="VEREADOR",ident=1):
    return {"CARGO":cargo,"NOME":name,"REFERENCIA_NOME":"Folha Mensal - Novembro","DIVISAO":"Câmara Municipal de Teresópolis","ID":ident,"PROVENTOS":9019,"DESCONTOS":0}

VISIBLE=[["Folha Mensal - Novembro","Pessoa Teste","VEREADOR","Câmara Municipal de Teresópolis"]]

class ExportAuditTest(unittest.TestCase):
    def test_export_ignores_filter(self):
        r=inspect_export([row(),row("Outra pessoa","ASSESSOR",2),row("Cargo semelhante","ASSESSOR DE VEREADOR",3)],VISIBLE)
        self.assertEqual(r["exact_cargo_rows"],1)
        self.assertEqual(r["other_cargo_rows"],2)
        self.assertTrue(r["visible_subset_reconciled"])
        self.assertFalse(r["validated_for_publication"])
        self.assertNotIn("Pessoa Teste",str(r))
    def test_missing_visible_identity(self):
        r=inspect_export([row("Outra pessoa")],VISIBLE)
        self.assertFalse(r["visible_subset_reconciled"])
    def test_duplicate_visible_row(self):
        r=inspect_export([row()],VISIBLE*2)
        self.assertFalse(r["visible_subset_reconciled"])
    def test_schema_drift(self):
        with self.assertRaises(ValueError):
            inspect_export([{"CARGO":"VEREADOR"}],VISIBLE)
    def test_duplicates_detectable(self):
        r=inspect_export([row(),row()],VISIBLE)
        self.assertEqual(r["unique_ids"],1)
        self.assertEqual(r["exact_cargo_rows"],2)
    def test_unknown_cargo_separate(self):
        r=inspect_export([row(),row("Sem cargo",None,2)],VISIBLE)
        self.assertEqual(r["unknown_cargo_rows"],1)
        self.assertEqual(r["other_cargo_rows"],0)
        self.assertEqual(r["field_type_counts"]["CARGO"]["NoneType"],1)
        self.assertFalse(r["validated_for_publication"])

    def test_csv_reconcile(self):
        raw=("Referência;Nome;Cargo;Divisão;Salario Base;Matrícula\nFolha Mensal - Novembro;Pessoa Teste;VEREADOR;Câmara Municipal de Teresópolis;9.019,00;1\n").encode()
        result=inspect_csv(raw,VISIBLE)
        self.assertTrue(result["base_salary_column"])
        self.assertEqual(result["monthly_reference_rows"],1)
        self.assertEqual(result["monthly_base_total_cents"],901900)
        self.assertEqual(result["monthly_distinct_registration"],1)
        self.assertEqual(result["monthly_division_matches"],1)
        self.assertEqual(result["visible_rows_matched"],1)
        self.assertNotIn("Pessoa Teste",str(result))
    def test_csv_unrecognized(self):
        self.assertFalse(inspect_csv(b"unknown;fields\n1;2",VISIBLE)["recognized_header"])
