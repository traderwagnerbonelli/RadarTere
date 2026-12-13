import json
import unittest
from pathlib import Path
class RosterTest(unittest.TestCase):
    def test_snapshot(self):
        data=json.loads((Path(__file__).resolve().parents[1]/"site/data/vereadores.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data["records"]),21)
        self.assertEqual(len({r["name"] for r in data["records"]}),21)
        self.assertEqual(data["source"],"https://camarateresopolis.com.br/vereadores-2025-2028/")
        for r in data["records"]:
            self.assertTrue(r["party"])
            for k in ("attendance","votes","proposals"):
                self.assertIsNone(r[k])
