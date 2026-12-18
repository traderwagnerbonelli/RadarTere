import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
class CoverageSnapshot(unittest.TestCase):
    def test_exact_catalog(self):
        catalog=json.loads((ROOT/"site/data/doe-catalog.json").read_text())
        coverage=json.loads((ROOT/"site/data/doe-triage-coverage.json").read_text())
        self.assertEqual(set(coverage["entries"]),{e["url"] for e in catalog["entries"]})
        from collector.doe_update import validate
        summary=validate(catalog,coverage)
        self.assertGreaterEqual(summary["documents"],185)
        self.assertGreaterEqual(summary["pages"],229)
        self.assertGreaterEqual(summary["candidate_pages"],3)
        original=[e for e in coverage["entries"].values() if e["run"] in {"49854333995","49860829499"}]
        self.assertEqual((len(original),sum(e["pages"] for e in original)),(185,229))
        for e in coverage["entries"].values():
            self.assertRegex(e["sha256"],r"^[0-9a-f]{64}$")
            self.assertRegex(e["run"],r"^\d+$")
            self.assertEqual(set(e),{"sha256","pages","run"})
    def test_aggregate_review(self):
        data=json.loads((ROOT/"data/payroll-aggregate-review.json").read_text())
        rows=[m for y in data["years"] for m in y["monthly"]]
        self.assertEqual(len(rows),24)
        self.assertEqual(sum(m["records"] or 0 for m in rows),483)
        self.assertEqual({m["competence"] for m in rows if m["records"] is None},{"2025-01"})
        self.assertEqual(sum(m["base_total_cents"] or 0 for m in rows),435407257)
        self.assertEqual(data["partial_base_total_cents"],435407257)
        historical=[m for m in rows if m["competence"]!="2026-12"]
        self.assertEqual(sum(m["base_total_cents"] or 0 for m in historical),416467357)
        self.assertEqual(sum(m["records"] or 0 for m in historical),462)
        self.assertFalse(data["validated_for_publication"])
        self.assertFalse(data["independent_document_audit"])
        self.assertFalse((ROOT/"site/data/payroll-aggregate-review.json").exists())
