# Bootstrap — Open Syllabi Template

**Role of this repo:** a workshop for the syllabus lifecycle: curriculum identity, registry extracts with gap tags, year-gated queues, and generated syllabi.

Keep your long-term notes (method, decisions, lessons) in your own knowledge base, not here. Promote lessons per [`docs/knowledge-promotion.md`](docs/knowledge-promotion.md).

## Every session (human + agent)

### 1. Intent

- [ ] Which curriculum year? (default is in `config/policy.json`; other years only when asked)
- [ ] Which course codes or priority ranks?
- [ ] Goal: seed, polish an extract, generate, validate, or promote a lesson?

### 2. Read first

| If… | Read |
|-----|------|
| New session | This file, [`AGENTS.md`](AGENTS.md), [`docs/conventions.md`](docs/conventions.md) |
| Current state | [`docs/workshop-status.md`](docs/workshop-status.md) |
| Consolidating a pile of old syllabi | [`skills/consolidate-syllabi/SKILL.md`](skills/consolidate-syllabi/SKILL.md) |
| Why it is built this way | [`docs/design-notes.md`](docs/design-notes.md) |

### 3. Three sources of truth (do not collapse)

| Spine | Location |
|-------|----------|
| **Identity** | `curriculum/sample_curriculum.csv` |
| **Content** | `registry/extracts/` (core values + gap tags) |
| **Form** | `templates/` (copy and fill; never edit a layout in place for one course) |

### 4. Standing generation policy (edit in `config/policy.json`)

| Rule | Sample value |
|------|--------------|
| Default curriculum year | 2025 |
| Hours | 1 lecture unit = 1.5 h/week; 1 lab unit = 3 × lecture = 4.5 h/week |
| Module weeks | 4 / 4 / 3 (quarter system) |
| Approved by | printed from policy on every syllabus |
| Prepared by | from `registry/faculty_assignments.csv` rules, else the extract |
| Missing content | stays empty and renders as TBD. Do not invent. |

### 5. Common command chain

Run from the `tools/` folder.

```bash
python build_syllabus_inventory.py
python match_syllabus_inventory.py
python extract_syllabus_markdown.py
python fill_extract_lineage.py
python validate_extracts.py
python select_priority_targets.py                    # default year
python select_priority_targets.py --curriculum-year 2026   # per-request year
python generate_syllabus.py --format both
python update_priority.py
python verify_registry.py
```

### 6. After a durable lesson

Update [`docs/workshop-status.md`](docs/workshop-status.md) when the mainline moves. Promote method lessons to your own notes.

## Layout (high level)

| Path | Role |
|------|------|
| `config/` | Policy (year gate, hours rule, approver, clock) |
| `curriculum/` | Identity source of truth |
| `archive/` | Historical syllabi (import fuel, not live truth) |
| `registry/` | Inventory, matches, extracts, gaps, assignments, targets |
| `trackers/` | Priority queue |
| `templates/` | Layouts |
| `tools/` | Scripts and tests |
| `managed/active/` | Generated syllabi |
| `skills/` | Agent procedures |
| `docs/` | Conventions, status, design notes |
