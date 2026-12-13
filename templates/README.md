# Templates

| Layout | Role |
|--------|------|
| `markdown/syllabus.md` | Default readable syllabus |
| `latex/syllabus_basic.tex` | Minimal LaTeX layout |
| `latex/syllabus_standard.tex` | Standard LaTeX layout used by `generate_syllabus.py --format tex` |

Placeholders look like `{{COURSE_CODE}}`. An unknown placeholder is an error, so a typo never silently renders blank. Copy a layout, then fill it; do not edit a layout in place for one course.

Compile a LaTeX sample:

```bash
pdflatex -interaction=nonstopmode -output-directory managed/active/BSENG/2025 managed/active/BSENG/2025/ENG101__INV-000001.tex
```
