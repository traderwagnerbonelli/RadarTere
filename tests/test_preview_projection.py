import json
import tempfile
import unittest
from pathlib import Path
from collector.preview_projection import project, news_projection
from collector.stage_site import stage

class PreviewProjectionTest(unittest.TestCase):
    def test_dossier_scope(self):
        data=project()
        self.assertEqual(len(data["dossiers"]),1)
        d=data["dossiers"][0]
        self.assertEqual({a["id"] for a in d["authors"]},{"rangel","erika-marra"})
        self.assertEqual(len(d["localities"]),5)
        self.assertIn("não pedidos",d["limit"])
        self.assertNotIn("vote",d)
        self.assertNotIn("attendance",d)
        self.assertNotIn("legal_name",json.dumps(data))
    def test_scope_and_counts(self):
        data=project()
        self.assertEqual(len(data["mandate_events"]),5)
        self.assertEqual(len(data["geo"]["labels"]),97)
        self.assertEqual(sum(len(y["months"]) for y in data["payroll"]["years"]),23)
        self.assertEqual(sum(y["rows"] for y in data["payroll"]["years"]),483)
        self.assertNotIn("salary",json.dumps(data))
    def test_stage_keeps_original_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/"preview"
            stage(dest)
            self.assertTrue((dest/"data/preview-evidence.json").exists())
            for name in ("propostas.json","bairros.json"):
                self.assertEqual(json.loads((dest/"data"/name).read_text())["records"],[])

    def test_reported_vote_is_not_full_roll(self):
        rows=project()["reported_votes"]
        self.assertEqual(len(rows),1)
        r=rows[0]
        self.assertEqual((r["person_id"],r["proposal_id"],r["choice"]),("rangel","PR-001-2025","Não"))
        self.assertEqual(r["source_kind"],"Notícia institucional")
        self.assertIn("não localizados",r["limit"])

    def test_reported_attendance_is_not_frequency(self):
        data=project()
        self.assertEqual(len(data["reported_attendance"]),1)
        r=data["reported_attendance"][0]
        self.assertEqual((r["person_id"],r["date"],r["status"]),("marcia-valentim","2025-12-11","Ausência noticiada"))
        self.assertIsNone(r["justification"])
        self.assertNotIn("attendance_rate",r)
        self.assertIn("não permite calcular frequência",r["limit"])
        self.assertIn("não equivale",r["limit"].lower())

    def test_session_scope(self):
        data=project()
        self.assertEqual(len(data["sessions"]),1)
        s=data["sessions"][0]
        self.assertEqual(s["date"],"2025-01-21")
        self.assertEqual(len(s["items"]),4)
        self.assertEqual(len({i["id"] for i in s["items"]}),4)
        self.assertEqual([i["author_type"] for i in s["items"]].count("Poder Executivo"),3)
        self.assertEqual({m["id"] for i in s["items"] for m in i["mentions"]},{"rangel","professora-amanda","fidel-faria"})
        self.assertTrue(all("vote" not in i and "attendance" not in i and "authors" not in i for i in s["items"]))
        self.assertIn("não são autoria",s["limit"])
        pr=next(i for i in s["items"] if i["id"]=="PR-001-2025")
        self.assertEqual([e["date"] for e in pr["followups"]],["2025-02-18"])
        self.assertTrue(all(not i["followups"] for i in s["items"] if i["id"]!="PR-001-2025"))

    def test_identity_2025_report(self):
        from collector.audit_payroll_2025 import verify
        with self.assertRaises(ValueError):
            verify(b"arquivo incorreto",{})
        a=Path(__file__).resolve().parents[1]/"data/payroll-identity-audit-2025.json"
        d=json.loads(a.read_text(encoding="utf-8"))
        self.assertEqual(sum(r["exact_candidate_name_matches"] for r in d["monthly_identity_coverage"]),231)
        self.assertFalse(d["validated_for_publication"])
        self.assertFalse(d["tenure_audit_complete"])
        self.assertIn("231 registros conciliados",project()["payroll"]["years"][0]["identity_status"])

    def test_news_scope(self):
        records=project()["news_records"]
        self.assertEqual(len(records),12)
        self.assertEqual(sum(r["role"]=="vereador" for r in records),6)
        self.assertEqual(sum("Alto" in r["localities"] for r in records),2)
        by_id={r["id"]:r for r in records}
        self.assertEqual(by_id["PL-022-2026"]["role"],"apresentador")
        self.assertIsNone(by_id["PL-076-2026"]["person"])
        self.assertTrue(all("vote" not in r and "attendance" not in r for r in records))

    def test_news_timeline(self):
        rows=project()["news_records"]
        r=next(x for x in rows if x["id"]=="PL-022-2026")
        self.assertEqual(len(r["timeline"]),2)
        self.assertEqual([e["date"] for e in r["timeline"]],["2026-03-03","2026-03-24"])
        self.assertEqual([e["status"] for e in r["timeline"]],["apresentação noticiada","aprovação noticiada"])
        self.assertEqual([e["role"] for e in r["timeline"]],["apresentador","vereador"])
        self.assertEqual(len({e["source"] for e in r["timeline"]}),2)
        self.assertEqual(sum(len(r["timeline"]) for r in rows),13)
        self.assertTrue(all("vote" not in e and "law_in_force" not in e for r in rows for e in r["timeline"]))
        loan=next(x for x in rows if x["id"]=="PLC-018-2025")
        self.assertEqual(loan["role"],"executivo")
        self.assertIsNone(loan["person"])

    def test_news_timeline_fail_closed(self):
        root=Path(__file__).resolve().parents[1]
        people={p["id"]:p["name"] for p in project()["people"]}
        raw=json.loads((root/"data/legislative-news-evidence-2026.json").read_text())
        r=next(x for x in raw["records"] if x["id"]=="PL-022-2026")
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp);(dest/"data").mkdir()
            path=dest/"data/legislative-news-evidence-2026.json"
            for bad in [[],[dict(r["followups"][0],source="https://example.org/fake")],[dict(r["followups"][0],status="sanção")]]:
                changed=json.loads(json.dumps(raw))
                next(x for x in changed["records"] if x["id"]=="PL-022-2026")["followups"]=bad
                path.write_text(json.dumps(changed))
                with self.assertRaises(ValueError):
                    news_projection(dest,people)

    def test_news_notes(self):
        notes=project()["news_notes"]
        self.assertEqual(len(notes),47)
        honors=[r for r in notes if r["id"].startswith("nota-2025-02-20-congratulacoes-")]
        self.assertEqual(len(honors),3)
        self.assertTrue(all(r["people"][0]["id"]=="dr-raimundo-amorim" and "número" in r["kind"] for r in honors))
        march=[r for r in notes if r["date"]=="2026-03-03"]
        self.assertEqual(len(march),7)
        both=next(r for r in march if r["id"]=="nota-2026-03-03-pavimento")
        self.assertEqual({p["id"] for p in both["people"]},{"paulinho-nogueira","andre-do-gas"})
        self.assertEqual(set(both["localities"]),{"Centro","Pimenteiras","Tenente Luiz Meireles"})
        self.assertIn("não comprovados",both["kind"])
        honor=next(r for r in notes if r["id"]=="nota-2026-04-28-minuto-silencio")
        self.assertIn("não equivale a moção",honor["kind"])
        october=[r for r in notes if r['date']=='2026-10-06']
        self.assertEqual(len(october),9)
        self.assertEqual({l for r in october for l in r['localities']},{'Canoas','Bonsucesso','Caleme','Posse','Vargem Grande'})
        self.assertEqual(sum('Posse' in r['localities'] for r in october),3)
        b=next(r for r in notes if r["localities"]==["Beiralinha"])
        self.assertIn("protocolo e aprovação não comprovados",b["kind"])
        self.assertEqual(b["people"][0]["role"],"sugestão")
        self.assertTrue(all(r["id"].startswith("nota-") for r in notes))
        agua=[r for r in notes if "Água Quente" in r["localities"]]
        self.assertEqual(len(agua),5)
        self.assertEqual(sum(r["kind"].startswith("requerimento aprovado") for r in agua),1)
        self.assertEqual(sum("Canoas" in r["localities"] for r in notes),2)
        self.assertEqual(sum(r["id"]=="PL-022-2026" for r in project()["news_records"]),1)

    def test_tce_coverage_only(self):
        audit=project()["tce_payroll"]
        rows=[r for y in audit["years"] for r in y["months"]]
        self.assertEqual(len(rows),24)
        self.assertEqual(sum(r["status"]=="coincidencia_numerica" for r in rows),20)
        self.assertEqual({r["competence"]:r["status"] for r in rows if r["status"]!="coincidencia_numerica"},{"2025-01":"somente_tce","2025-08":"divergencia_numerica","2026-11":"somente_csv","2026-12":"somente_csv"})
        self.assertTrue(all(set(r)=={"competence","status"} for r in rows))
        self.assertNotIn("cents",json.dumps(audit))
        self.assertNotIn("quantity",json.dumps(audit))

    def test_annual_budget_is_not_payroll(self):
        d=project();b=d["annual_budget"]
        self.assertEqual(b["paid_cents"],2660637238)
        self.assertEqual(b["committed_cents"],2700205910)
        self.assertEqual(b["personnel_and_charges_paid_cents"],2402314794)
        self.assertEqual(b["authorized_cents"]-b["committed_cents"],b["remaining_authorization_cents"])
        self.assertNotIn("paid_cents",d["payroll"])
        self.assertEqual(len(b["sources"]),3)
        self.assertTrue(all(len(s["sha256"])==64 for s in b["sources"]))
        self.assertTrue(b["hash_run"].endswith("/50125271901"))


class ElectionProjectionTest(unittest.TestCase):
    def test_election_snapshot(self):
        d=project()
        e=d["election"]
        self.assertEqual(len(e["records"]),22)
        self.assertEqual({r["id"] for r in e["records"]},{p["id"] for p in d["people"]})
        self.assertEqual(next(r["votes_received"] for r in e["records"] if r["id"]=="andre-do-gas"),1500)
        self.assertEqual(next(r["votes_received"] for r in e["records"] if r["id"]=="vereador-toto-online"),780)
        self.assertTrue(all(set(r)=={"id","votes_received","zones"} for r in e["records"]))
        self.assertIn("Não são votos em plenário",e["scope"])

class PurposePanelTest(unittest.TestCase):
    def test_classification_counts_and_coauthors(self):
        import shutil, subprocess
        node=shutil.which("node")
        if not node:
            self.skipTest("Node.js indisponível")
        root=Path(__file__).resolve().parents[1]
        js="""
const assert=require('node:assert/strict');
const m=require('./site/dashboard-model.js');
const d=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
const all=m.classifiedRows(d);
assert.equal(all.length,30);
assert.equal(all.filter(r=>r.number).length,9);
assert.equal(new Set(all.map(r=>r.key)).size,all.length);
assert.equal(m.categoryRows(all,'honor').length,4);
assert.equal(m.categoryRows(m.classifiedRows(d,'dr-raimundo-amorim'),'honor').length,3);
assert.equal(m.categoryRows(m.classifiedRows(d,'paulinho-nogueira'),'honor').length,0);
assert.equal(m.categoryRows(all,'oversight').length,4);
assert.equal(m.categoryRows(all,'improvement').length,2);
assert.equal(all.filter(r=>r.number==='PL-022-2026').length,1);
assert.equal(all.filter(r=>r.number==='PL-197-2025').length,1);
assert.ok(m.classifiedRows(d,'rangel').some(r=>r.number==='PL-197-2025'));
assert.ok(m.classifiedRows(d,'erika-marra').some(r=>r.number==='PL-197-2025'));
assert.ok(!all.some(r=>r.key.startsWith('session:')||r.key.includes('minuto-silencio')||r.number==='PL-010-2026'));
assert.equal(m.categoryRows(all,'legislation').length,17);
assert.equal(m.categoryRows(all,'other').length,3);
const road=all.find(r=>r.key==='note:nota-2025-05-15-rj130');
assert.deepEqual(road.localities,['Motas','Soledade']);
assert.equal(road.people.length,2);
assert.ok(m.classifiedRows(d,'vitinho').some(r=>r.key===road.key));
assert.ok(m.classifiedRows(d,'rangel').some(r=>r.key===road.key));
const theater=all.find(r=>r.key==='note:nota-2025-05-15-dia-teatro');
assert.equal(theater.category,'honor');
assert.equal(theater.links.length,2);
assert.equal(all.filter(r=>r.links.some(l=>l.label==='Abrir notícia da primeira votação')).length,7);
assert.ok(!all.some(r=>r.key.endsWith('-vivendas')||r.key.endsWith('-pimentel')));
assert.ok(all.every(r=>r.links.length>0&&r.people.length>0));
"""
        subprocess.run([node,"-e",js],cwd=root,input=json.dumps(project()),text=True,check=True)
