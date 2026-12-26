import json
import unittest
import tempfile
from pathlib import Path
from datetime import date
from collector.tce_payroll import parse,compare,changes,collect,query,main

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
    def test_changes_detect_edit_removal_and_addition(self):
        old=parse(blob([row(),row("02"),row("03")]),2025)
        new=parse(blob([row(),row("02",amount=2),row("04")]),2025)
        d=changes(new,old)
        self.assertEqual([r["status"] for r in d["months"]],["inalterado","agregado_alterado","competencia_nao_retornada","nova_competencia"])
        self.assertEqual(sum(r["review_required"] for r in d["months"]),3)
        self.assertTrue(d["response_hash_changed"])

    def test_hash_change_without_semantic_change(self):
        a=parse(blob([row(),row("02")]),2025)
        b=parse(blob([row("02"),row()]),2025)
        d=changes(b,a)
        self.assertTrue(d["response_hash_changed"])
        self.assertFalse(any(r["review_required"] for r in d["months"]))

    def test_future_year_no_csv_no_false_comparison(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);(root/"data").mkdir()
            base=parse(blob([row()]),2025)
            (root/"data/tce-payroll-audit.json").write_text(json.dumps({"unit":"CAMARA TERESOPOLIS","group":"Agente Político","validated_for_publication":False,"run":"run","checked":"2025-02-01","years":[base]}))
            (root/"data/payroll-aggregate-review.json").write_text(json.dumps({"years":[{"year":"2025","monthly":[{"competence":"2025-01","records":21,"base_total_cents":18939900}]}]}))
            def fetcher(y):return blob([dict(row(),Ano=y,Anomes=f"{y}/01")])
            result=collect(root,fetcher,today=date(2027,2,20),delay=0)
            self.assertEqual([r["year"] for r in result["years"]],[2025,2026,2027])
            self.assertFalse(result["years"][-1]["csv_review_available"])
            self.assertEqual(result["years"][-1]["comparison"],[])
            self.assertEqual(result["years"][-1]["changes"]["months"][0]["status"],"nova_competencia")
            self.assertFalse(result["validated_for_publication"])
            result=collect(root,fetcher,today=date(2027,1,20),delay=0)
            self.assertEqual([r["year"] for r in result["years"]],[2025,2026])
            self.assertIn("ano=2028",query(2028))
            with self.assertRaises(ValueError):query(2029)

    def test_compare_rejects_duplicates_and_half_missing(self):
        a=parse(blob([row()]),2025)
        r={"competence":"2025-01","records":21,"base_total_cents":18939900}
        for rows in ([r,r],[dict(r,base_total_cents=None)]):
            with self.assertRaises(ValueError):compare(a,{"year":"2025","monthly":rows})
    def test_artifact_is_valid_json(self):
        from unittest.mock import patch
        from contextlib import redirect_stdout
        from io import StringIO
        with tempfile.TemporaryDirectory() as t, patch("collector.tce_payroll.collect",return_value={"years":[],"validated_for_publication":False}), redirect_stdout(StringIO()):
            p=Path(t)/"report.json"
            main(p)
            self.assertFalse(json.loads(p.read_text())["validated_for_publication"])

    def test_transient_timeout_single_retry(self):
        from urllib.error import URLError
        from unittest.mock import patch
        from collector.tce_payroll import fetch
        for failure in (TimeoutError("read"),URLError(TimeoutError("handshake"))):
            with patch("collector.tce_payroll.fetch_once",side_effect=[failure,b"ok"]) as call, patch("collector.tce_payroll.time.sleep") as pause:
                self.assertEqual(fetch(2025),b"ok")
                self.assertEqual(call.call_count,2)
                pause.assert_called_once_with(15)

    def test_timeout_twice_fails_without_third_attempt(self):
        from urllib.error import URLError
        from unittest.mock import patch
        from collector.tce_payroll import fetch
        with patch("collector.tce_payroll.fetch_once",side_effect=URLError(TimeoutError("handshake"))) as call, patch("collector.tce_payroll.time.sleep"):
            with self.assertRaises(URLError):fetch(2025)
            self.assertEqual(call.call_count,2)

    def test_no_retry_http_or_invalid_data(self):
        from urllib.error import HTTPError, URLError
        from unittest.mock import patch
        from collector.tce_payroll import fetch
        for failure in (HTTPError("https://example.org",403,"forbidden",None,None),URLError("dns"),ValueError("unexpected response")):
            with patch("collector.tce_payroll.fetch_once",side_effect=failure) as call, patch("collector.tce_payroll.time.sleep") as pause:
                with self.assertRaises(type(failure)):fetch(2025)
                call.assert_called_once_with(2025)
                pause.assert_not_called()
