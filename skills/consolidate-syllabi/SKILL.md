---
name: consolidate-syllabi
description: Use when a pile of old syllabi (any format, any year) must be turned into one consistent, current set. Registers files, matches them to the curriculum, extracts content with gap tags, fills from the curriculum or title-matched peers, and generates new syllabi under policy. Never invents content.
---

# Consolidate syllabi

Run from the workshop root. Read `BOOTSTRAP.md` and `docs/conventions.md` first.

## 0. Confirm intent

Ask or confirm: curriculum year (default from `config/policy.json`), course codes or ranks, and whether the goal is a full consolidation or a few courses.

## 1. Register the archive

1. Put old syllabi under `archive/<PROGRAM>/` (copy, never move originals).
2. `python tools/build_syllabus_inventory.py`
3. Check `registry/syllabus_inventory.csv`: Office lock files (`~$…`) and READMEs are skipped; anything odd can be set to `ignore` with a note.

## 2. Match to the curriculum

1. `python tools/match_syllabus_inventory.py`
2. Review `unmatched` rows and `low` confidence matches by hand. Do not guess a code: set the tracker row to `needs_code_resolve` or `needs_rematch` and ask the owner.

## 3. Extract

1. `python tools/extract_syllabus_markdown.py` (or your own extractor for DOCX/PDF, see `docs/design-notes.md`).
2. Read tables as tables. Never convert one mark or letter into another, never infer weeks, tools, or mappings.

## 4. Fill and validate

1. `python tools/fill_extract_lineage.py`: structure from the curriculum, narrative only from a peer with the same code family and the same normalized title.
2. `python tools/validate_extracts.py`: every required gap must be closed by a human or stay a visible gap.

## 5. Queue and generate

1. `python tools/select_priority_targets.py` (add `--curriculum-year` only if the owner named another year).
2. `python tools/generate_syllabus.py --format both`
3. `python tools/update_priority.py` and `python tools/verify_registry.py`.

## 6. Report

List what was generated, what still has gaps (by course and field), which rows are on hold and why, and any matches that need a human. Offer to promote durable lessons per `docs/knowledge-promotion.md`.

## Hard rules

- Do not invent outcomes, weeks, tools, titles, or codes.
- Do not edit templates for a single course.
- Do not rewrite the curriculum to match the display hours rule.
- Commit only when the owner asks.
