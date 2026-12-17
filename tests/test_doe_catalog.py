import copy
import json
import unittest
from pathlib import Path
from collector.doe_catalog import project_catalog

ROOT=Path(__file__).resolve().parents[1]
RUN="https://github.com/traderwagnerbonelli/RadarTere/actions/runs/49818991862"

class DOECatalogTest(unittest.TestCase):
    def test_real_published_catalog(self):
        d=json.loads((ROOT/"site/data/doe-catalog.json").read_text(encoding="utf-8"))
        by_year={i["year"]:i["count"] for i in d["indexes"]}
        self.assertGreaterEqual(by_year[2025],106)
        self.assertGreaterEqual(by_year[2026],79)
        self.assertEqual(len(d["entries"]),sum(by_year.values()))
        self.assertEqual(len({e["url"] for e in d["entries"]}),len(d["entries"]))
        self.assertEqual(len([e for e in d["entries"] if e["date"]=="2025-08-08" and e["edition"]==65]),2)
        # Projecting the public metadata again validates all fields and source URLs.
        raw={"retrieved_at":d["retrieved_at"],"indexes":[dict(i,entries=[dict(e,index_url=i["url"]) for e in d["entries"] if e["date"].startswith(str(i["year"]))]) for i in d["indexes"]]}
        self.assertEqual(project_catalog(raw,d['run']),d)
        bad=copy.deepcopy(raw);bad["indexes"][0]["entries"][0]["url"]="https://example.org/doc.pdf"
        with self.assertRaises(ValueError): project_catalog(bad,RUN)
        bad=copy.deepcopy(raw);bad["indexes"][0]["entries"].append(bad["indexes"][0]["entries"][0]);bad["indexes"][0]["count"]+=1
        with self.assertRaises(ValueError): project_catalog(bad,RUN)
