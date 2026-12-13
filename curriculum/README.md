# Curriculum (identity source of truth)

`sample_curriculum.csv` is invented. Columns: `Year`, `Term`, `Code`, `Title`, `Lec Hrs`, `Lab Hrs`, `Credit Units`, `Prerequisites`, `Co-requisites`, `Paired`, `Care Taker`, `Curriculum Year`, `Program`.

- `Care Taker` is the owning unit's label. `ENG/MFG` is a shared cell; `GS` is a service course owned elsewhere.
- Keep a dated backup before structural edits (see `docs/conventions.md`).
- Put source documents under `curriculum/sources/` for provenance only.
