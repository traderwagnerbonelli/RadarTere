import json
import unittest
from pathlib import Path
class SampleTest(unittest.TestCase):
    def test_provenance(self):
        data=json.loads((Path(__file__).resolve().parents[1]/"data/sample.json").read_text(encoding="utf-8"))
        self.assertIn("não exaustiva",data["coverage"])
        for record in data["records"]:
            self.assertTrue(record["source"].startswith("https://camarateresopolis.com.br/"))
            self.assertIsNone(record["attendance"])
            self.assertIsNone(record["vote"])
if __name__ == "__main__":
    unittest.main()
