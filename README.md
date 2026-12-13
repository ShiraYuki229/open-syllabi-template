# Open Syllabi Template

A small, generic **workshop for managing the syllabus lifecycle** of an academic program: keep the curriculum as the source of identity, register and match archived syllabi, extract their content into CSV registries with per-field gap tags, and generate clean, consistent syllabi (Markdown and LaTeX) under a written policy.

Everything in this repository is invented sample data. Replace it with your own.

> **The workshop executes; your notes remember the method.** Keep durable lessons in your own knowledge base and keep extracts, generated files, and trackers here.

## The idea in one picture

```text
 archive/ (old syllabi)        curriculum/ (identity: what courses exist)
        │                              │
        ▼                              ▼
 build_syllabus_inventory ──► match_syllabus_inventory
        │                              │
        ▼                              ▼
 extract_syllabus_markdown ──► registry/extracts/ (content + gap tags)
                                       │
                     fill_extract_lineage (curriculum + title-gated peers)
                                       │
                          select_priority_targets (year gate, owner gate)
                                       │
                                generate_syllabus ──► managed/active/
```

Three sources of truth, never collapsed:

| Spine | Where | Holds |
|-------|-------|-------|
| **Identity** | `curriculum/sample_curriculum.csv` | Which courses exist, units, prerequisites, owner label |
| **Content** | `registry/extracts/` | What each syllabus says, with a trust tag per field |
| **Form** | `templates/` | The layout every generated syllabus follows |

## Quick start

Requires Python 3.10 or newer. No packages to install.

```bash
cd tools
python build_syllabus_inventory.py       # register files in archive/
python match_syllabus_inventory.py       # link them to curriculum rows
python extract_syllabus_markdown.py      # read the Markdown syllabi into extracts
python fill_extract_lineage.py           # fill structure from curriculum, narrative from peers
python select_priority_targets.py        # year-gated queue (default year in config/policy.json)
python generate_syllabus.py --format both
python update_priority.py                # refresh the tracker
python verify_registry.py                # integrity checks
python -m unittest discover -s tests     # unit tests
```

Seed a course that has a curriculum row but no archived syllabus (only identity and structure are filled, everything else stays an honest gap):

```bash
python seed_curriculum_syllabus.py --code ENG102 --program BSENG --curriculum-year 2025
```

## Layout

```text
open-syllabi-template/
├── README.md  BOOTSTRAP.md  AGENTS.md  LICENSE
├── config/policy.json          # year gate, hours rule, module weeks, approver, clock
├── curriculum/                 # identity source of truth (sample CSV)
├── archive/                    # historical syllabi: import fuel, not live truth
├── registry/                   # inventory, matches, extracts, gaps, assignments, targets
├── trackers/priority-courses.csv
├── templates/                  # markdown/ and latex/ layouts with {{PLACEHOLDERS}}
├── tools/                      # the scripts, plus tests/
├── managed/active/             # generated syllabi (sample output)
├── skills/consolidate-syllabi/ # agent skill: the consolidation procedure
└── docs/                       # conventions, status card, promotion rule, design notes
```

## Policy in one paragraph

`config/policy.json` sets the default curriculum year, the credit-hour rule (for example 1 lecture unit = 1.5 hours per week, 1 lab unit = 3 times that), module weeks (4/4/3), the approver printed on every syllabus, and the clock used to decide whether a slot is already due. The curriculum file is never rewritten to match these display rules.

## Adapting it to your institution

1. Replace `curriculum/sample_curriculum.csv` with your curriculum (keep the columns).
2. Edit `config/policy.json` and `registry/faculty_assignments.csv`.
3. Put your archived syllabi under `archive/<PROGRAM>/`. The sample extractor reads Markdown; add an extractor for DOCX or PDF if that is what you have (see `docs/design-notes.md`).
4. Adjust the layouts in `templates/`.

See `BOOTSTRAP.md` for the session routine and `AGENTS.md` for the rules an AI agent should follow here.

## License

MIT, Copyright 2026 Gawayne Escalona. See `LICENSE`.

Built with Grok Build and Grok Bot.
