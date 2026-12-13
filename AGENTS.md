# Agent rules — Open Syllabi Template

Applies to any coding or assistant agent working in this repository.

## Bootstrap first

Load `BOOTSTRAP.md`. Confirm the **curriculum year** (default is in `config/policy.json`; other years only if the owner named them), the **course codes** if any, and the **goal** (seed, polish, generate, validate, promote, housekeeping). Day-to-day rules: `docs/conventions.md`. Current state: `docs/workshop-status.md`.

## Non-negotiables

1. **Workshop is not your notes system.** Keep extracts, generated files, and trackers here; keep method memory in your own knowledge base. Promote per `docs/knowledge-promotion.md`.
2. **Three sources of truth, never collapsed.** Identity is `curriculum/`, content is `registry/extracts/`, form is `templates/`.
3. **Never edit a layout in place for one course.** Copy, then fill. Change a template only to change every future syllabus.
4. **Default year comes from policy.** Other years are per request. Do not retarget rows onto a sibling year unless the conventions allow it.
5. **Do not invent content.** No invented outcomes, weeks, tools, or mappings. Empty stays empty and renders as TBD.
6. **Do not invent titles or codes.** Holds that survive hygiene: `getting_from_faculty`, `not_yet_offered`, `needs_content`, `needs_rematch`, `needs_code_resolve`. A human resolves rematch and code-resolve.
7. **Family fallback is title-gated.** A peer may fill narrative fields only when the code family and the normalized title both match.
8. **Owner label is exact.** Filter on the exact Care Taker label; shared cells (for example `ENG/MFG`) only with `--include-shared-caretaker`.
9. **Inspect before mutating.** Propose before large restructures, mass deletes, or git reset/clean. Commit only when the owner asks.
10. **Prefer checked-in scripts** in `tools/` over one-off commands, and run `python tools/verify_registry.py` after changing registries.

## Standing maintenance

If the promotion rule or the dual-system split changes, update `docs/knowledge-promotion.md` and `BOOTSTRAP.md` together.
