# Registry

CSV registries are the **system of record** for syllabus files and lifecycle status. Trust the registry `status` field over folder location.

| File | Purpose |
|------|---------|
| `syllabus_inventory.csv` | One row per discovered syllabus file (path, guesses, status) |
| `syllabus_matches.csv` | Zero or more curriculum links per inventory row |
| `faculty_assignments.csv` | Preparer rules by program, curriculum year, and code pattern |
| `priority_targets.csv` | Year-gated generate queue (derived by `select_priority_targets.py`) |
| `extracts/` | Extracted values and per-field gap tags |

Encoding: UTF-8 with BOM. Re-scanning preserves `inventory_id` for the same `relative_path`; IDs are never reassigned.

## Lifecycle statuses (`status`)

| Status | Meaning |
|--------|---------|
| `discovered` / `indexed` | File found, metadata guessed from the path and name |
| `matched` / `unmatched` | Linked (or not) to a curriculum row |
| `extract-ready` | Cleared for extraction |
| `extracted` | Values present in the extract CSVs |
| `active` | A generated syllabus exists |
| `superseded` / `duplicate` / `ignore` | Replaced, duplicated, or not a syllabus |

```text
indexed → matched | unmatched
matched → extract-ready → extracted → active → superseded
any → duplicate | ignore   (with a note)
```

## `syllabus_matches.csv`

`match_confidence`: `high` (one curriculum year) · `medium` (several years) · `low` (family match). `match_method`: `filename` · `folder` · `manual` · `content`. `is_primary`: the newest curriculum year; the extractor prefers the match whose year equals the year printed in the document.
