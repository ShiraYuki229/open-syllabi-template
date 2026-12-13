import tempfile
import unittest
from pathlib import Path

import conftest_path  # noqa: F401
import build_syllabus_inventory as bi
import extract_lib as xl
import fill_extract_lineage as fl
import match_syllabus_inventory as mi
import select_priority_targets as st
import update_priority as up
import generate_syllabus as gen
import syllabus_lib as lib

CUR = [
    {"Year": "1", "Term": "1", "Code": "ENG101", "Title": "INTRO", "Lec Hrs": "3", "Lab Hrs": "0",
     "Credit Units": "3.0", "Prerequisites": "", "Co-requisites": "", "Paired": "", "Care Taker": "ENG",
     "Curriculum Year": "2025", "Program": "BSENG"},
    {"Year": "1", "Term": "1", "Code": "ENG101-2", "Title": "INTRO", "Lec Hrs": "3", "Lab Hrs": "0",
     "Credit Units": "3.0", "Prerequisites": "MTH1", "Co-requisites": "", "Paired": "", "Care Taker": "ENG",
     "Curriculum Year": "2026", "Program": "BSENG"},
]

SAMPLE_MD = """# ENG101 — Intro

- Curriculum Year: 2025
- Prepared by: Dr. X
- Prerequisite: None
- Credit Units: 3

## Course Description

A sufficiently long description of the introductory course for gap detection.

## Course Outcomes

1. First outcome.
2. Second outcome.

## Modules

1. Alpha | lecture: 10 | lab: 0
"""


class PipelineTests(unittest.TestCase):
    def test_inventory_ids_are_stable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "archive" / "BSENG").mkdir(parents=True)
            (root / "archive" / "BSENG" / "ENG101_Syllabus.md").write_text("x")
            (root / "archive" / "BSENG" / "~$ENG101.docx").write_text("lock")
            old_root = lib.ROOT
            lib.ROOT = root
            try:
                rows = bi.build_rows(root / "archive", [], {"BSENG"}, "2026-01-01")
                self.assertEqual([r["inventory_id"] for r in rows], ["INV-000001"])
                self.assertEqual(rows[0]["program_guess"], "BSENG")
                (root / "archive" / "BSENG" / "ENG102_Syllabus.md").write_text("y")
                rows2 = bi.build_rows(root / "archive", rows, {"BSENG"}, "2026-01-02")
                self.assertEqual(rows2[0]["inventory_id"], "INV-000001")
                self.assertEqual(rows2[1]["inventory_id"], "INV-000002")
            finally:
                lib.ROOT = old_root

    def test_match_exact_and_family(self):
        inv = [{"inventory_id": "INV-000001", "status": "indexed", "code_guess": "ENG101", "program_guess": "BSENG"},
               {"inventory_id": "INV-000002", "status": "indexed", "code_guess": "ENG101-3", "program_guess": ""}]
        out = mi.match_rows(inv, CUR)
        first = [m for m in out if m["inventory_id"] == "INV-000001"]
        self.assertEqual(len(first), 1)
        self.assertEqual(first[0]["match_confidence"], "high")
        second = [m for m in out if m["inventory_id"] == "INV-000002"]
        self.assertTrue(all(m["match_confidence"] == "low" for m in second))
        self.assertEqual(sum(m["is_primary"] == "yes" for m in second), 1)

    def test_parse_markdown(self):
        v = xl.parse_markdown_syllabus(SAMPLE_MD)
        self.assertEqual(v["course_code"], "ENG101")
        self.assertEqual(v["course_title"], "Intro")
        self.assertEqual(v["prerequisite"], "None")
        self.assertEqual(v["co_requisite"], "")
        self.assertEqual(v["course_outcome_2"], "Second outcome.")
        self.assertEqual(v["course_outcome_3"], "")
        self.assertEqual(v["m1_lecture_hrs"], "10")

    def test_gap_tags(self):
        v = xl.parse_markdown_syllabus(SAMPLE_MD)
        core = {"inventory_id": "INV-000001", **v}
        gaps = {g["field_id"]: g["status"] for g in xl.compute_gaps(core)}
        self.assertEqual(gaps["course_description"], "present")
        self.assertEqual(gaps["course_outcome_3"], "missing")
        self.assertEqual(gaps["approved_by"], "missing")

    def test_lineage_is_title_gated(self):
        base = {f: "" for f in lib.CORE_CSV_FIELDS}
        peer = dict(base, inventory_id="INV-1", program="BSENG", curriculum_year="2025", code="ENG101",
                    title="INTRO", course_description="Peer description long enough to be a real one.",
                    course_outcome_1="Peer outcome")
        same = dict(base, inventory_id="INV-2", program="BSENG", curriculum_year="2026", code="ENG101-2", title="INTRO")
        other = dict(base, inventory_id="INV-3", program="BSENG", curriculum_year="2026", code="ENG101-3", title="DIFFERENT")
        cores, gaps = fl.fill([peer, same, other], CUR, "2026-01-01")
        self.assertEqual(same["course_outcome_1"], "Peer outcome")
        self.assertEqual(other["course_outcome_1"], "")
        tags = {(g["inventory_id"], g["field_id"]): g["status"] for g in gaps}
        self.assertEqual(tags[("INV-2", "course_outcome_1")], "from_lineage")
        self.assertEqual(same["prerequisite"], "MTH1")
        self.assertEqual(tags[("INV-2", "prerequisite")], "from_curriculum")

    def test_select_year_and_owner_gate(self):
        cores = [{"program": "BSENG", "curriculum_year": "2025", "code": "ENG101", "title": "INTRO",
                  "inventory_id": "INV-1", "gap_count_required": "0"},
                 {"program": "BSENG", "curriculum_year": "2026", "code": "ENG101-2", "title": "INTRO",
                  "inventory_id": "INV-2", "gap_count_required": "1"}]
        self.assertEqual(len(st.select(cores, CUR, 2025, "ENG", False)), 1)
        self.assertEqual(len(st.select(cores, CUR, 2026, "ENG", False)), 0)
        self.assertEqual(len(st.select(cores, CUR, 2026, "ENG", False, allow_gaps=True)), 1)

    def test_slot_due(self):
        due = up.slot_due(2025, 2, 1)
        self.assertEqual(due, (2026, 1))
        self.assertEqual(up.slot_status(due, (2026, 1)), "due")
        self.assertEqual(up.slot_status(up.slot_due(2026, 3, 1), (2026, 1)), "not_yet_due")

    def test_prepared_by_rule(self):
        rules = [{"program": "*", "curriculum_year": "*", "code_pattern": "ENG399", "prepared_by": "Dr. P"}]
        self.assertEqual(gen.prepared_by({"program": "BSENG", "curriculum_year": "2026", "code": "ENG399"}, rules), "Dr. P")
        self.assertEqual(gen.prepared_by({"program": "BSENG", "curriculum_year": "2026", "code": "ENG3991", "prepared_by": "Q"}, rules), "Q")


if __name__ == "__main__":
    unittest.main()
