"""Fill empty extract fields from the curriculum (structure) or a peer extract (narrative).

* from_curriculum: title, prerequisite, co-requisite, credit units (identity and structure only).
  A blank prerequisite or co-requisite cell in the curriculum means "None".
* from_lineage: description, outcomes, module titles, copied only from a peer with the SAME
  code family AND the same normalized title (title gate). Never across different electives.
Fields that stay empty remain empty; nothing is invented. Re-computes gap tags.
Usage:  python tools/fill_extract_lineage.py
"""
from __future__ import annotations

import datetime as dt

import extract_lib as xl
import syllabus_lib as lib


def curriculum_row(core: dict, curriculum: list[dict]) -> dict | None:
    for row in curriculum:
        if (row["Program"], row["Curriculum Year"], row["Code"]) == (core["program"], core["curriculum_year"], core["code"]):
            return row
    return None


def find_peer(core: dict, cores: list[dict]) -> dict | None:
    family = lib.code_family(core["code"])
    peers = [
        p for p in cores
        if p["inventory_id"] != core["inventory_id"]
        and lib.code_family(p["code"]) == family
        and lib.titles_match(p["title"], core["title"])
    ]
    peers.sort(key=lambda p: p["curriculum_year"], reverse=True)
    return peers[0] if peers else None


def fill(cores: list[dict], curriculum: list[dict], today: str) -> tuple[list[dict], list[dict]]:
    all_gaps: list[dict] = []
    for core in cores:
        tags: dict[str, str] = {}
        cur = curriculum_row(core, curriculum)
        if cur:
            source = {
                "course_code": cur["Code"], "course_title": cur["Title"].title(),
                "prerequisite": cur["Prerequisites"].strip() or "None",
                "co_requisite": cur["Co-requisites"].strip() or "None",
                "credit_units": str(lib.to_float(cur["Credit Units"])).rstrip("0").rstrip("."),
            }
            for field in lib.FROM_CURRICULUM:
                if not core.get(field, "").strip() and source[field].strip():
                    core[field] = source[field].strip()
                    tags[field] = "from_curriculum"
        peer = find_peer(core, cores)
        if peer:
            for field in lib.FROM_LINEAGE:
                if not core.get(field, "").strip() and peer.get(field, "").strip():
                    core[field] = peer[field]
                    tags[field] = "from_lineage"
        gaps = xl.compute_gaps(core, tags, today)
        core["gap_count_core"], core["gap_count_required"] = xl.count_gaps(gaps)
        all_gaps.extend(gaps)
    return cores, all_gaps


def main() -> None:
    cores = lib.read_csv(lib.CORE_PATH)
    cores, gaps = fill(cores, lib.load_curriculum(), dt.date.today().isoformat())
    lib.write_csv(lib.CORE_PATH, lib.CORE_CSV_FIELDS, cores)
    lib.write_csv(lib.GAPS_PATH, lib.GAP_CSV_FIELDS, gaps)
    print(f"extract rows refreshed: {len(cores)}")


if __name__ == "__main__":
    main()
