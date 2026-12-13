"""Extract fields from matched Markdown syllabi into registry/extracts/.

Writes syllabus_extract_core.csv (values) and syllabus_extract_gaps.csv (per-field trust tags).
Existing extract rows are replaced for the same inventory_id; others are kept.
Usage:  python tools/extract_syllabus_markdown.py [--inventory-id INV-000001 ...]
"""
from __future__ import annotations

import argparse
import datetime as dt

import extract_lib as xl
import syllabus_lib as lib


def primary_match(inv_id: str, matches: list[dict], doc_year: str) -> dict | None:
    mine = [m for m in matches if m["inventory_id"] == inv_id]
    if doc_year:
        for m in mine:
            if m["curriculum_year"] == doc_year:
                return m
    prim = [m for m in mine if m["is_primary"] == "yes"]
    return prim[0] if prim else None


def run(only: set[str]) -> None:
    inventory = lib.read_csv(lib.INVENTORY_PATH)
    matches = lib.read_csv(lib.MATCHES_PATH)
    core_rows = {r["inventory_id"]: r for r in lib.read_csv(lib.CORE_PATH)}
    gap_rows = [g for g in lib.read_csv(lib.GAPS_PATH)]
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    today = dt.date.today().isoformat()
    done = 0
    for inv in inventory:
        if inv["format"] != "md" or inv["status"] not in {"matched", "extract-ready", "extracted"}:
            continue
        if only and inv["inventory_id"] not in only:
            continue
        text = (lib.ROOT / inv["relative_path"]).read_text(encoding="utf-8")
        values = xl.parse_markdown_syllabus(text)
        match = primary_match(inv["inventory_id"], matches, values["curriculum_year_doc"])
        if not match:
            continue
        row = {
            "inventory_id": inv["inventory_id"], "program": match["program"],
            "curriculum_year": match["curriculum_year"], "code": match["code"],
            "title": match["title"], "source_path": inv["relative_path"],
            "source_format": inv["format"], "extracted_at": now, "extract_method": "rules",
            "extract_confidence": match["match_confidence"] or "low",
        }
        row.update(values)
        gaps = xl.compute_gaps(row, today=today)
        row["gap_count_core"], row["gap_count_required"] = xl.count_gaps(gaps)
        core_rows[inv["inventory_id"]] = row
        gap_rows = [g for g in gap_rows if g["inventory_id"] != inv["inventory_id"]] + gaps
        inv["status"] = "extracted"
        done += 1
    lib.write_csv(lib.CORE_PATH, lib.CORE_CSV_FIELDS, sorted(core_rows.values(), key=lambda r: r["inventory_id"]))
    lib.write_csv(lib.GAPS_PATH, lib.GAP_CSV_FIELDS, sorted(gap_rows, key=lambda g: (g["inventory_id"], g["field_id"])))
    lib.write_csv(lib.INVENTORY_PATH, lib.INVENTORY_FIELDS, inventory)
    print(f"extracted: {done}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory-id", action="append", default=[])
    run(set(ap.parse_args().inventory_id))
