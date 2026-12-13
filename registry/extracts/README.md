# Extract registry

Structured field extracts and per-field gap tags.

| File | Purpose |
|------|---------|
| `syllabus_extract_core.csv` | One row per `inventory_id`: identity columns plus value fields |
| `syllabus_extract_gaps.csv` | One row per checklist field per inventory row |

Value fields (`CORE_FIELDS` in `tools/syllabus_lib.py`): course code and title, curriculum year on the document, preparer, approver, prerequisite, co-requisite, credit units and hours, description, outcomes 1–3, module titles, module lecture and lab hours.

Gap `status` values and severities are documented in [`docs/conventions.md`](../../docs/conventions.md).

Tools: `extract_syllabus_markdown.py` (parse), `fill_extract_lineage.py` (fill from curriculum or title-matched peers), `validate_extracts.py` (report required gaps), `seed_curriculum_syllabus.py` (curriculum-only seed).
