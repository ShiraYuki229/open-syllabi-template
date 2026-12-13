"""Refresh the priority tracker (trackers/priority-courses.csv).

* Slot Due / Slot Status come from the curriculum row and the clock in config/policy.json:
  cohort year C, year level Y, term T -> first taught in A.Y. (C+Y-1)-(C+Y), term T.
* Status: hold statuses are preserved; a row with an active generated syllabus becomes 'generated'.
Usage:  python tools/update_priority.py
"""
from __future__ import annotations

import syllabus_lib as lib


def slot_due(cohort_year: int, year_level: int, term: int) -> tuple[int, int]:
    return cohort_year + year_level - 1, term


def slot_status(due: tuple[int, int], clock: tuple[int, int]) -> str:
    return "due" if due <= clock else "not_yet_due"


def main() -> None:
    policy = lib.load_policy()
    clock = (int(policy["clock"]["academic_year_start"]), int(policy["clock"]["term"]))
    cur = {(r["Program"], r["Curriculum Year"], r["Code"]): r for r in lib.load_curriculum()}
    active = {(r["program"], r["curriculum_year"], r["code"])
              for r in lib.read_csv(lib.CORE_PATH)
              if any(i["inventory_id"] == r["inventory_id"] and i["status"] == "active"
                     for i in lib.read_csv(lib.INVENTORY_PATH))}
    rows = lib.read_csv(lib.PRIORITY_PATH)
    for row in rows:
        key = (row["Program"], row["Curriculum Year"], row["Code"])
        c = cur.get(key)
        if not c:
            row["Slot Due"], row["Slot Status"] = "", "unknown"
            continue
        row["Title"], row["Year Level"], row["Term"] = c["Title"], c["Year"], c["Term"]
        due = slot_due(int(c["Curriculum Year"]), int(c["Year"]), int(c["Term"]))
        row["Slot Due"] = f"A.Y. {due[0]}-{due[0] + 1} Term {due[1]}"
        row["Slot Status"] = slot_status(due, clock)
        if row["Status"] not in lib.HOLD_STATUSES and key in active:
            row["Status"] = "generated"
    lib.write_csv(lib.PRIORITY_PATH, lib.PRIORITY_FIELDS, rows)
    print(f"priority rows refreshed: {len(rows)}")


if __name__ == "__main__":
    main()
