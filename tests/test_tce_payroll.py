import json
import unittest
from collector.tce_payroll import parse,compare

def row(month="01",unit="CAMARA TERESOPOLIS",amount=189399.00,quantity=21):
    return {"Ano":2025,"Anomes":"2025/"+month,"UnidadeGestora":unit,"Quantidade":quantity,"Remuneracao":amount,"SituacaoFuncional":"Agente Político","Grupo":"Agente Político"}

def blob(rows,count=None):
    return json.dumps({"SituacoesFuncionais":rows,"Count":len(rows) if count is None else count}).encode()

class TcePayrollTest(unittest.TestCase):
    def test_unit_exact_and_cents(self):
        out=parse(blob([row(),row(unit="PREFEITURA TERESOPOLIS")]),2025)
        self.assertEqual(out["monthly"],[{"competence":"2025-01","quantity":21,"remuneration_cents":18939900}])
        self.assertEqual(len(out["sha256"]),64)
    def test_duplicate_and_wrong_year(self):
        for raw in (blob([row(),row()]),blob([dict(row(),Ano=2026)]),blob([row()],count=2),blob([row(amount=1.234)])):
            with self.assertRaises(ValueError):parse(raw,2025)
    def test_invalid_group_or_no_unit(self):
        for raw in (blob([dict(row(),Grupo="Efetivo")]),blob([row(unit="PREFEITURA TERESOPOLIS")])):
            with self.assertRaises(ValueError):parse(raw,2025)
    def test_comparison_does_not_fill_missing_month(self):
        t=parse(blob([row(),row("02"),row("03",amount=1)]),2025)
        l={"year":"2025","monthly":[{"competence":"2025-01","records":None,"base_total_cents":None},{"competence":"2025-02","records":21,"base_total_cents":18939900},{"competence":"2025-03","records":21,"base_total_cents":18939900},{"competence":"2025-04","records":21,"base_total_cents":18939900}]}
        r=compare(t,l)
        self.assertEqual([x["comparison"] for x in r],["somente_tce","coincidencia_numerica","divergencia_numerica","somente_csv"])
        self.assertIsNone(r[0]["csv_salary_base_cents"])
