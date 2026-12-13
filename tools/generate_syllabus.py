"""Generate syllabi (Markdown and/or LaTeX) from extracts + curriculum + policy.

Rules enforced here (see docs/conventions.md):
  * Curriculum is never rewritten; generated hours follow config/policy.json.
  * Approved-by comes from policy; prepared-by from registry/faculty_assignments.csv.
  * Empty fields stay empty (rendered as TBD). Nothing is invented.
Usage:
  python tools/generate_syllabus.py                      # all rows in registry/priority_targets.csv
  python tools/generate_syllabus.py --inventory-id INV-000001 --format both
"""
from __future__ import annotations

import argparse
import re

import syllabus_lib as lib

TBD = "TBD (not in source)"


def prepared_by(core: dict, assignments: list[dict]) -> str:
    for a in assignments:
        if a["program"] not in ("*", core["program"]):
            continue
        if a["curriculum_year"] not in ("*", core["curriculum_year"]):
            continue
        if re.fullmatch(a["code_pattern"], core["code"]):
            return a["prepared_by"]
    return core.get("prepared_by", "")


def build_context(core: dict, cur: dict | None, policy: dict, assignments: list[dict]) -> dict:
    units = lib.to_float(core.get("credit_units") or (cur or {}).get("Credit Units"))
    lab = lib.is_lab_row(cur) if cur else core["code"].upper().endswith("L")
    lec_h, lab_h = lib.generated_hours(units, lab, policy)
    mods = []
    for i, weeks in enumerate(policy["module_weeks"], start=1):
        mods.append({
            "n": i, "title": core.get(f"module_{i}_title", ""),
            "lec": core.get(f"m{i}_lecture_hrs", ""), "lab": core.get(f"m{i}_lab_hrs", ""),
            "weeks": weeks,
        })
    return {
        "code": core["code"], "title": core.get("course_title") or core["title"].title(), "program": core["program"],
        "year": core["curriculum_year"],
        "prereq": core.get("prerequisite", ""), "coreq": core.get("co_requisite", ""),
        "credit": f"{lib.fmt_num(units)} units ({lib.fmt_num(lec_h)} lecture / {lib.fmt_num(lab_h)} lab hours per week)",
        "prepared": prepared_by(core, assignments), "approved": policy["approved_by"],
        "description": core.get("course_description", ""),
        "outcomes": [core.get(f"course_outcome_{i}", "") for i in (1, 2, 3)],
        "modules": mods,
    }


def render_markdown(ctx: dict, policy: dict, template: str) -> str:
    def v(x):
        return x if str(x).strip() else TBD
    outcomes = "\n".join(f"{i}. {v(o)}" for i, o in enumerate(ctx["outcomes"], start=1))
    rows = "\n".join(
        f"| {m['n']} | {v(m['title'])} | {m['lec'] or '-'} | {m['lab'] or '-'} | {m['weeks']} |" for m in ctx["modules"]
    )
    return lib.render_template(template, {
        "INSTITUTION": policy["institution_name"], "ACADEMIC_YEAR": policy["academic_year_label"],
        "TERM_SYSTEM": policy["term_system"],
        "COURSE_CODE": ctx["code"], "COURSE_TITLE": ctx["title"], "PROGRAM": ctx["program"],
        "CURRICULUM_YEAR": ctx["year"], "PREREQUISITE": ctx["prereq"] or "None",
        "CO_REQUISITE": ctx["coreq"] or "None", "CREDIT_LINE": ctx["credit"],
        "PREPARED_BY": v(ctx["prepared"]), "APPROVED_BY": ctx["approved"],
        "DESCRIPTION": v(ctx["description"]), "OUTCOMES_ITEMS": outcomes, "MODULE_ROWS": rows,
    })


def render_latex(ctx: dict, policy: dict, template: str) -> str:
    e = lib.latex_escape
    def v(x):
        return e(x) if str(x).strip() else e(TBD)
    outcomes = "\n".join(f"  \\item {v(o)}" for o in ctx["outcomes"])
    rows = "\n".join(
        f"{m['n']} & {v(m['title'])} & {e(m['lec'] or '-')} & {e(m['lab'] or '-')} & {m['weeks']} \\\\" for m in ctx["modules"]
    )
    return lib.render_template(template, {
        "INSTITUTION": e(policy["institution_name"]), "ACADEMIC_YEAR": e(policy["academic_year_label"]),
        "TERM_SYSTEM": e(policy["term_system"]),
        "COURSE_CODE": e(ctx["code"]), "COURSE_TITLE": e(ctx["title"]), "PROGRAM": e(ctx["program"]),
        "CURRICULUM_YEAR": e(ctx["year"]), "PREREQUISITE": e(ctx["prereq"] or "None"),
        "CO_REQUISITE": e(ctx["coreq"] or "None"), "CREDIT_LINE": e(ctx["credit"]),
        "PREPARED_BY": v(ctx["prepared"]), "APPROVED_BY": e(ctx["approved"]),
        "DESCRIPTION": v(ctx["description"]), "OUTCOMES_ITEMS": outcomes, "MODULE_ROWS": rows,
    })


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", default=str(lib.TARGETS_PATH))
    ap.add_argument("--inventory-id", action="append", default=[])
    ap.add_argument("--format", choices=["md", "tex", "both"], default="md")
    a = ap.parse_args()

    policy = lib.load_policy()
    cores = {r["inventory_id"]: r for r in lib.read_csv(lib.CORE_PATH)}
    ids = a.inventory_id or [t["inventory_id"] for t in lib.read_csv(lib.Path(a.targets))]
    curriculum = {(r["Program"], r["Curriculum Year"], r["Code"]): r for r in lib.load_curriculum()}
    assignments = lib.read_csv(lib.ASSIGNMENTS_PATH)
    inventory = lib.read_csv(lib.INVENTORY_PATH)
    inv_by_id = {r["inventory_id"]: r for r in inventory}
    md_tpl = (lib.ROOT / "templates" / "markdown" / "syllabus.md").read_text(encoding="utf-8")
    tex_tpl = (lib.ROOT / "templates" / "latex" / "syllabus_standard.tex").read_text(encoding="utf-8")

    written = 0
    for inv_id in ids:
        core = cores.get(inv_id)
        if not core:
            print(f"skip {inv_id}: no extract row")
            continue
        cur = curriculum.get((core["program"], core["curriculum_year"], core["code"]))
        ctx = build_context(core, cur, policy, assignments)
        folder = lib.MANAGED_DIR / "active" / core["program"] / core["curriculum_year"]
        folder.mkdir(parents=True, exist_ok=True)
        stem = f"{core['code']}__{inv_id}"
        if a.format in ("md", "both"):
            (folder / f"{stem}.md").write_text(render_markdown(ctx, policy, md_tpl), encoding="utf-8")
        if a.format in ("tex", "both"):
            (folder / f"{stem}.tex").write_text(render_latex(ctx, policy, tex_tpl), encoding="utf-8")
        inv_by_id[inv_id]["managed_path"] = (folder / f"{stem}.md").relative_to(lib.ROOT / "managed").as_posix()
        inv_by_id[inv_id]["status"] = "active"
        written += 1
    lib.write_csv(lib.INVENTORY_PATH, lib.INVENTORY_FIELDS, inventory)
    print(f"generated: {written}")


if __name__ == "__main__":
    main()
