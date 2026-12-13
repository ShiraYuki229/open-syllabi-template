"""Build registry/priority_targets.csv: the year-gated queue of extracts ready to generate.

Gates: curriculum year (default from config/policy.json), Care Taker label (exact match;
shared cells such as ENG/GS only with --include-shared-caretaker), and no open required gaps.
Usage:  python tools/select_priority_targets.py [--curriculum-year 2026] [--include-shared-caretaker]
"""
from __future__ import annotations

import argparse

import syllabus_lib as lib


def select(cores, curriculum, year, label, include_shared, allow_gaps=False):
    cur = {(r["Program"], r["Curriculum Year"], r["Code"]): r for r in curriculum}
    out = []
    for core in cores:
        if core["curriculum_year"] != str(year):
            continue
        row = cur.get((core["program"], core["curriculum_year"], core["code"]))
        if not row or not lib.caretaker_ok(row["Care Taker"], label, include_shared):
            continue
        if not allow_gaps and int(core["gap_count_required"] or 0) > 0:
            continue
        out.append({k: core[k] for k in lib.TARGET_FIELDS})
    return out


def main() -> None:
    policy = lib.load_policy()
    ap = argparse.ArgumentParser()
    ap.add_argument("--curriculum-year", type=int, default=policy["default_curriculum_year"])
    ap.add_argument("--caretaker", default=policy["care_taker"])
    ap.add_argument("--include-shared-caretaker", action="store_true")
    ap.add_argument("--allow-gaps", action="store_true")
    a = ap.parse_args()
    targets = select(lib.read_csv(lib.CORE_PATH), lib.load_curriculum(), a.curriculum_year,
                     a.caretaker, a.include_shared_caretaker, a.allow_gaps)
    lib.write_csv(lib.TARGETS_PATH, lib.TARGET_FIELDS, targets)
    print(f"targets for {a.curriculum_year}: {len(targets)}")


if __name__ == "__main__":
    main()
