import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"collector"))
from source_monitor import compare, subsidy_candidates, historical_entries

def e(n,url):
    return dict(date="2026-12-08",edition=n,kind="regular",url=url)

class MonitorTest(unittest.TestCase):
    def test_changes(self):
        a,b,c,d=e(1,"a"),e(2,"b"),e(3,"c"),e(4,"d")
        delta=compare([a,b,c],[a,e(2,"b2"),d])
        self.assertEqual(delta["unchanged"],1)
        self.assertEqual(delta["added"],[d])
        self.assertEqual(delta["missing"],[c])
        self.assertEqual(delta["changed"],[{"previous":b,"current":e(2,"b2")}])
    def test_duplicate(self):
        with self.assertRaises(ValueError):compare([e(1,"a"),e(1,"b")],[])
        with self.assertRaises(ValueError):compare([],[e(1,"a"),e(2,"a")])
    def test_pistas_not_facts(self):
        rows,blank=subsidy_candidates(["Fixa os subsídios dos Vereadores 2025 a 2028"," ","Subsídio de servidor","vereadores e subsídios"])
        self.assertEqual([r["page"] for r in rows],[1,4])
        self.assertIn("anos_2025_e_2028",rows[0]["tags"])
        self.assertEqual(blank,[2])

    def test_historical_variants(self):
        source="https://camarateresopolis.com.br/diario-oficial-2024/"
        html='<a href="/a.pdf">DOE - Edição 01 Ano 7 - Regular | 01 DE JULHO DE 2024</a><a href="/b.pdf">DOE - Edição 01 Ano 7 - Regular | 01 DE JULHO DE 2024</a><a href="/c.pdf">DOE - Edição 01 Ano 7 - Regular | 01 DE JANEIRO DE 2024</a>'
        rows,variants,unexpected=historical_entries(html,source)
        self.assertEqual((len(rows),variants,unexpected),(2,1,0))
