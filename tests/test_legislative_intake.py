import copy
import hashlib
import tempfile
import unittest
from datetime import date
from pathlib import Path

from collector.legislative_intake import validate


class IntakeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        raw = b"synthetic test fixture only"
        (self.root / "sample.csv").write_bytes(raw)
        e = {"evidence_id": "s", "reference": "synthetic row 1"}
        self.data = {
            "schema_version": 1,
            "sources": [{"id": "s", "file": "sample.csv", "sha256": hashlib.sha256(raw).hexdigest(),
                         "official_url": "https://camarateresopolis.com.br/synthetic-test-only/"}],
            "propositions": [dict(e, id="p", date="2025-01-01", type="PL", number="1", year="2025",
                                  summary="synthetic", author_ids=["pessoa"])],
            "sessions": [dict(e, id="sess", date="2025-01-02", type="ordinaria")],
            "attendance": [dict(e, session_id="sess", person_id="pessoa", status="presente")],
            "votes": [dict(e, session_id="sess", proposition_id="p", ballot_id="first",
                           person_id="pessoa", vote="nao", nominal=True)],
        }

    def run_validation(self):
        return validate(self.data, {"pessoa"}, self.root, date(2026, 12, 26))

    def test_quarantine_only(self):
        result = self.run_validation()
        self.assertFalse(result["publish"])
        self.assertEqual(result["coverage"], "unknown")
        self.assertEqual(result["counts_of_received_rows"]["votes"], 1)

    def test_collective_not_nominal(self):
        self.data["votes"][0]["nominal"] = False
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_missing_vote_is_not_zero_coverage(self):
        self.data["votes"] = []
        self.assertEqual(self.run_validation()["coverage"], "unknown")

    def test_duplicate_vote(self):
        row = copy.deepcopy(self.data["votes"][0])
        row["vote"] = "sim"
        self.data["votes"].append(row)
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_second_ballot_allowed(self):
        row = dict(self.data["votes"][0], ballot_id="second")
        self.data["votes"].append(row)
        self.assertEqual(self.run_validation()["counts_of_received_rows"]["votes"], 2)

    def test_unknown_person(self):
        self.data["votes"][0]["person_id"] = "unknown"
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_missing_proposition(self):
        self.data["propositions"] = []
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_source_hash(self):
        (self.root / "sample.csv").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_unapproved_host(self):
        self.data["sources"][0]["official_url"] = "https://example.com/"
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_future_date(self):
        self.data["sessions"][0]["date"] = "2027-01-01"
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_duplicate_attendance(self):
        self.data["attendance"].append(dict(self.data["attendance"][0], status="ausente"))
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_unknown_author(self):
        self.data["propositions"][0]["author_ids"] = ["unknown"]
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_duplicate_matter_under_different_id(self):
        self.data["propositions"].append(dict(self.data["propositions"][0], id="p2"))
        with self.assertRaises(ValueError):
            self.run_validation()

    def test_path_escape(self):
        self.data["sources"][0]["file"] = "../sample.csv"
        with self.assertRaises(ValueError):
            self.run_validation()


if __name__ == "__main__":
    unittest.main()
