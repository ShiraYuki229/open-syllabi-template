"""Seed an extract row for a course that has a curriculum row but no archived syllabus.

Only identity and structure come from the curriculum; narrative fields stay empty (gaps)
until a human or a title-matched peer supplies them. Nothing is invented.
Usage:  python tools/seed_curriculum_syllabus.py --code ENG102 --program BSENG --curriculum-year 2025
"""
from __future__ import annotations

import argparse
import datetime as dt

import extract_lib as xl
import fill_extract_lineage as fl
import syllabus_lib as lib


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--code", required=True)
    ap.add_argument("--program", required=True)
    ap.add_argument("--curriculum-year", required=True)
    a = ap.parse_args()

    cur = next((r for r in lib.load_curriculum()
                if (r["Program"], r["Curriculum Year"], r["Code"]) == (a.program, a.curriculum_year, a.code)), None)
    if not cur:
        raise SystemExit("no such curriculum row")
    inventory = lib.read_csv(lib.INVENTORY_PATH)
    rel = f"seed/{a.program}/{a.curriculum_year}/{a.code}"
    if any(r["relative_path"] == rel for r in inventory):
        raise SystemExit("already seeded")
    next_id = 1 + max((int(r["inventory_id"].split("-")[1]) for r in inventory), default=0)
    inv_id = f"INV-{next_id:06d}"
    today = dt.date.today().isoformat()
    inventory.append({
        "inventory_id": inv_id, "relative_path": rel, "file_name": a.code, "format": "seed",
        "program_guess": a.program, "code_guess": a.code, "title_guess": cur["Title"].title(),
        "cohort_folder": "curriculum-seed", "status": "extracted", "managed_path": "",
        "notes": "seeded from curriculum", "last_reviewed": today, "content_hash": "",
    })
    core = {f: "" for f in lib.CORE_CSV_FIELDS}
    core.update({
        "inventory_id": inv_id, "program": a.program, "curriculum_year": a.curriculum_year,
        "code": a.code, "title": cur["Title"], "source_path": rel, "source_format": "seed",
        "extracted_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "extract_method": "curriculum-seed", "extract_confidence": "low",
    })
    cores = lib.read_csv(lib.CORE_PATH) + [core]
    cores, gaps = fl.fill(cores, lib.load_curriculum(), today)
    lib.write_csv(lib.CORE_PATH, lib.CORE_CSV_FIELDS, cores)
    lib.write_csv(lib.GAPS_PATH, lib.GAP_CSV_FIELDS, gaps)
    lib.write_csv(lib.INVENTORY_PATH, lib.INVENTORY_FIELDS, inventory)
    print(f"seeded {a.code} as {inv_id}")


if __name__ == "__main__":
    main()
