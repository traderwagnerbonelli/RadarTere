import json
import unittest
import tempfile
from pathlib import Path
from collector.payroll_crosscheck import read_sip,crosscheck
from collector.payroll import SOURCE

SHA="a"*64
def fixture():
    return {"year":"2025","source":SOURCE,"sha256":SHA,"covered_months":1,"partial_base_total_cents":18939900,"independent_document_audit":False,"validated_for_publication":False,"monthly_reports":[{"competence":"2025-01","monthly_records":21,"base_total_cents":18939900,"source":SOURCE,"sha256":SHA,"internal_reconciliation":True,"validated_for_publication":False,"coverage":"servidores ativos; referência folha mensal; cargo exato vereador"},{"competence":"2025-02","status":"sem_referencia_identificada","monthly_records":None,"base_total_cents":None,"validated_for_publication":False}]}
def tce(year):
    return json.dumps({"Count":2,"SituacoesFuncionais":[{"Ano":year,"Anomes":f"{year}/{m:02}","UnidadeGestora":"CAMARA TERESOPOLIS","Quantidade":21,"Remuneracao":189399,"SituacaoFuncional":"Agente Político","Grupo":"Agente Político"} for m in (1,2)]}).encode()

class CrosscheckTest(unittest.TestCase):
    def test_fresh_matches_and_missing_not_filled(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"sip.jsonl";p.write_text(json.dumps({"portal_http_status":200})+"\n"+json.dumps({"annual_csv_audit":fixture()}))
            d=crosscheck(p,2025,fetcher=tce)
            self.assertEqual(d["summary"],{"coincidencia_numerica":1,"divergencia_numerica":0,"somente_tce":1,"somente_csv":0})
            self.assertFalse(d["validated_for_publication"])
            self.assertIsNone(d["comparison"][1]["csv_salary_base_cents"])
            self.assertEqual(d["sip_sha256"],SHA)
    def test_reject_untrusted_report(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"sip.jsonl"
            for a in (dict(fixture(),source="https://example.com"),dict(fixture(),partial_base_total_cents=2),dict(fixture(),validated_for_publication=True),dict(fixture(),covered_months=2)):
                p.write_text(json.dumps({"annual_csv_audit":a}))
                with self.assertRaises(ValueError):read_sip(p,2025)
            p.write_text("\n".join([json.dumps({"annual_csv_audit":fixture()})]*2))
            with self.assertRaises(ValueError):read_sip(p,2025)
