# Operating conventions

Day-to-day rules for this workshop. Session start: [`BOOTSTRAP.md`](../BOOTSTRAP.md). Agent rules: [`AGENTS.md`](../AGENTS.md).

## Curriculum source of truth

- **File:** `curriculum/sample_curriculum.csv` (columns: Year, Term, Code, Title, Lec Hrs, Lab Hrs, Credit Units, Prerequisites, Co-requisites, Paired, Care Taker, Curriculum Year, Program).
- **Before structural edits** (column changes, bulk program or year work) copy a dated backup next to it, for example `sample_curriculum.backup_YYYYMMDD_HHMMSS.csv`.
- Source documents (PDF, spreadsheets) can live under `curriculum/sources/` for provenance only.
- **Do not** rewrite curriculum hours or units to match the syllabus display rule below. The curriculum stays the institutional source; generated syllabi apply a display rule.
- **Year-to-year identity:** a code or title difference is not one kind of change. Classify suffix recode, title wording, family recode, and owner or program change separately before matching across years.

### Slot due (priority tracker)

`Year Level`, `Term`, `Slot Due` and `Slot Status` come from the matched curriculum row. They are not the generate gate.

| Field | Meaning |
|-------|---------|
| Slot Due | First academic year that slot is taught: cohort year *C*, year level *Y*, term *T* gives A.Y. (*C*+*Y*−1)–(*C*+*Y*), term *T* |
| Slot Status | `due` or `not_yet_due` against the clock in `config/policy.json`; `unknown` without a curriculum row |

**Status** stays the pipeline hold (`generated`, `getting_from_faculty`, `needs_content`, …). Do not collapse "not yet due" into Status. Refresh with `python tools/update_priority.py`.

## Credit-hours display rule (sample)

| Component | Rule |
|-----------|------|
| 1 lecture unit | 1.5 hours/week |
| 1 laboratory unit | 3 × lecture = 4.5 hours/week |

Set the numbers in `config/policy.json` (`hours_per_lecture_unit`, `lab_multiplier`). Lab detection for generation: lab hours with no lecture hours in the curriculum row, or a course code ending in `L` with no lecture hours.

## Module weeks

| System | Module weeks | Total |
|--------|--------------|------:|
| Quarter (sample default) | 4 / 4 / 3 | 11 |
| Trimester (legacy example) | 5 / 5 / 4 | 14 |

When mapping a legacy 5/5/4 week plan into 4/4/3: for each module, new week 1 = old weeks 1 + 2 combined; remaining old weeks map one-to-one onto the remaining new weeks. Never invent weeks: missing weeks stay empty.

## Owner scope (Care Taker label)

In-scope syllabi are courses whose curriculum `Care Taker` equals the owning unit's label (sample: `ENG`).

| Rule | Detail |
|------|--------|
| Default filter | Exact match on the label |
| Shared cells | Cells such as `ENG/MFG` only with `--include-shared-caretaker` |
| Not the same as | A different label (for example `GS` service courses) |

## Approver and preparer

- **Approved by** is printed from `approved_by` in `config/policy.json` on every generated syllabus, overriding peer text.
- **Prepared by** comes from the first matching rule in `registry/faculty_assignments.csv` (program, curriculum year, and a full-match regular expression on the code, with `*` as a wildcard), otherwise from the extract.

## Gap tags (trust per field)

| Status | Meaning |
|--------|---------|
| `present` | Value found in the document |
| `missing` | Not found or empty |
| `partial` | Found but too short to trust (descriptions under 40 characters) |
| `from_curriculum` | Identity or structure filled from the curriculum row |
| `from_lineage` | Narrative copied from a peer extract with the same code family and the same normalized title |
| `conflict` | Document disagrees with the match (reserved for your extractor) |

Required fields: code, title, description, outcome 1. Core fields: prerequisites, credits, outcomes 2 and 3, preparer, approver, module titles, curriculum year on the document.

## Lineage rules

- Structure (title, prerequisite, co-requisite, units) may come from the curriculum.
- Narrative (description, outcomes, module titles) may come only from a title-matched peer.
- Different titles under the same code stem (electives, exit-exam variants) are never interchangeable.
- Mappings such as outcome-to-competency matrices are never copied across different courses.

## Encoding

Registry CSVs are UTF-8 with BOM so spreadsheet software opens them correctly. The tools read and write that encoding.
