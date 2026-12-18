"""Dashboard reads only the already-reviewed public projection."""
import json
import subprocess
import unittest
from pathlib import Path
from collector.preview_projection import project

ROOT = Path(__file__).resolve().parents[1]

class DashboardTest(unittest.TestCase):
    def test_public_dashboard_model(self):
        script = r"""
const assert=require('node:assert/strict');
const fs=require('node:fs');
const model=require('./site/dashboard-model.js');
const {d,roster}=JSON.parse(fs.readFileSync(0,'utf8'));
assert.equal(roster.records.length,21);
for(const p of roster.records){
  const id=model.id(p), rows=model.person(d,id);
  assert.ok(rows);
  assert.equal(rows.numbered,new Set([...rows.docs,...rows.reports].map(x=>x.id)).size);
  assert.ok(!Object.hasOwn(rows,'attendance')&&!Object.hasOwn(rows,'salary')&&!Object.hasOwn(rows,'votes'));
  assert.ok(model.history(rows,id).every(e=>e.source.startsWith('https://camarateresopolis.com.br/')));
}
const hygor=model.person(d,'hygor-faraco');
assert.equal(hygor.reports.filter(r=>r.id==='PL-022-2026').length,1);
assert.equal(model.history(hygor,'hygor-faraco').filter(r=>r.title.startsWith('PL-022-2026')).length,2);
const agua=model.district(d,'agua quente');
assert.equal(agua.notes.length,5);
assert.equal(model.district(d,'').notes.length,0);
assert.equal(model.person(null,'x'),null);
assert.equal(model.person(d,'unknown').numbered,0);
assert.equal(model.person(d,'unknown').notes.length,0);
"""
        roster=json.loads((ROOT/"site/data/vereadores.json").read_text(encoding="utf-8"))
        subprocess.run(["node","-e",script], input=json.dumps({"d":project(),"roster":roster}), text=True, cwd=ROOT, check=True)
    def test_static_dashboard(self):
        html=(ROOT/"site/index.html").read_text(encoding="utf-8")
        for item in ("person-grid","district-form","detail-dialog","budget-value","party-filter","dashboard-model.js","dashboard.js","aria-labelledby"):
            self.assertIn(item,html)
        for name in ("dashboard-model.js","dashboard.js"):
            subprocess.run(["node","--check",str(ROOT/"site"/name)],check=True)
