# Workshop status card

Current state, open limitations, and local identifiers. This file stays in the workshop; do not promote it to your notes system.

| Item | State |
|------|-------|
| Data | Invented sample data only (3 archived syllabi, 1 curriculum-seeded syllabus, 18 curriculum rows) |
| Default curriculum year | 2025 (`config/policy.json`) |
| Extractor | Markdown only. DOCX and PDF extractors are yours to add |
| Official form | Markdown and LaTeX layouts in `templates/` |
| Last verified | Run `python tools/verify_registry.py` and `python -m unittest discover -s tools/tests` |

## Open limitations

- Only Markdown syllabi are parsed. See `docs/design-notes.md` for how to add a DOCX extractor.
- Outcome-to-competency matrices and weekly coverage tables are not modeled in the sample. Add fields to `CORE_FIELDS` in `tools/syllabus_lib.py` and to the template when you need them.
