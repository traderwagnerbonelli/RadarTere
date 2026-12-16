import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
class CoverageSnapshot(unittest.TestCase):
    def test_exact_catalog(self):
        catalog=json.loads((ROOT/"site/data/doe-catalog.json").read_text())
        coverage=json.loads((ROOT/"site/data/doe-triage-coverage.json").read_text())
        self.assertEqual(set(coverage["entries"]),{e["url"] for e in catalog["entries"]})
        self.assertEqual(len(coverage["entries"]),185)
        self.assertEqual(sum(e["pages"] for e in coverage["entries"].values()),229)
        self.assertEqual(coverage["candidate_pages"],3)
        for e in coverage["entries"].values():
            self.assertRegex(e["sha256"],r"^[0-9a-f]{64}$")
            self.assertIn(e["run"],{"49854333995","49860829499"})
            self.assertEqual(set(e),{"sha256","pages","run"})
    def test_aggregate_review(self):
        data=json.loads((ROOT/"data/payroll-aggregate-review.json").read_text())
        rows=[m for y in data["years"] for m in y["monthly"]]
        self.assertEqual(len(rows),24)
        self.assertEqual(sum(m["records"] or 0 for m in rows),462)
        self.assertEqual({m["competence"] for m in rows if m["records"] is None},{"2025-01","2026-12"})
        self.assertEqual(sum(m["base_total_cents"] or 0 for m in rows),416467357)
        self.assertEqual(data["partial_base_total_cents"],416467357)
        self.assertFalse(data["validated_for_publication"])
        self.assertFalse(data["independent_document_audit"])
        self.assertFalse((ROOT/"site/data/payroll-aggregate-review.json").exists())
