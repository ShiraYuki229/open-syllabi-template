# Design notes

Why the workshop is shaped this way, in generic terms.

## Workshop and notes are separate

The workshop does work and holds artifacts: extracts, generated syllabi, trackers. A separate notes system holds method: why a rule exists, what failed, what was decided. Mixing them makes the workshop a second, worse notes system and makes the notes system carry binary clutter.

## Three spines

Identity (what courses exist), content (what each syllabus says), and form (how a syllabus looks) change for different reasons and at different speeds. Keeping them in separate files means a template restyle never touches content, and a curriculum revision never rewrites extracts.

## Gap tags instead of guessing

Every field carries a trust tag. A value copied from the curriculum or from a peer is tagged as such, and a value nobody supplied stays empty and renders as "TBD (not in source)". The tag, not the generated file, tells a reviewer what to double-check.

## Title-gated lineage

Course codes drift between curriculum versions (`ENG101` to `ENG101-2`). Copying narrative content between family members is useful only when they are really the same course, so the fallback requires the same code family and the same normalized title.

## Hours are a display rule

Institutional credit hours and the weekly hours printed on a syllabus can follow different conventions. The workshop computes printed hours from a policy and never rewrites the curriculum.

## Adding a DOCX extractor

1. Read the file (for example with python-docx) and map it to the same dictionary `parse_markdown_syllabus` returns (`CORE_FIELDS`).
2. Prefer table-aware reading: read the course-coverage table cells, not flattened text.
3. Call it from a copy of `tools/extract_syllabus_markdown.py` for `format == "docx"`, and reuse `compute_gaps` so trust tags stay uniform.
4. Add a fixture and a test under `tools/tests/`.

## Adding fields

Add the field name to `CORE_FIELDS` (and `SEVERITY` if it should be checked) in `tools/syllabus_lib.py`, parse it in `tools/extract_lib.py`, and add a placeholder to the templates. Existing CSVs gain the new column on the next extract run.
