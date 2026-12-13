"""Link inventory rows to curriculum rows (identity) and write syllabus_matches.csv.

Match order: exact code (+ program guess when present), then code family
(ENG101-2 -> ENG101) at lower confidence. Newest curriculum year is primary.
Usage:  python tools/match_syllabus_inventory.py
"""
from __future__ import annotations

import syllabus_lib as lib


def candidates(code: str, program: str, curriculum: list[dict]) -> tuple[list[dict], str, str]:
    def pick(pred):
        return [r for r in curriculum if pred(r) and (not program or r["Program"] == program)]

    exact = pick(lambda r: r["Code"].upper() == code.upper())
    if exact:
        return exact, ("high" if len({r["Curriculum Year"] for r in exact}) == 1 else "medium"), "filename"
    family = lib.code_family(code)
    fam = pick(lambda r: lib.code_family(r["Code"]) == family)
    if fam:
        return fam, "low", "filename"
    return [], "", ""


def match_rows(inventory: list[dict], curriculum: list[dict]) -> list[dict]:
    out = []
    for inv in inventory:
        if inv["status"] == "ignore" or not inv["code_guess"]:
            continue
        found, confidence, method = candidates(inv["code_guess"], inv["program_guess"], curriculum)
        ordered = sorted(found, key=lambda r: r["Curriculum Year"], reverse=True)
        for idx, row in enumerate(ordered):
            out.append({
                "inventory_id": inv["inventory_id"], "program": row["Program"],
                "curriculum_year": row["Curriculum Year"], "code": row["Code"],
                "title": row["Title"], "year": row["Year"], "term": row["Term"],
                "match_confidence": confidence, "match_method": method,
                "is_primary": "yes" if idx == 0 else "no",
            })
    return out


def main() -> None:
    curriculum = lib.load_curriculum()
    inventory = lib.read_csv(lib.INVENTORY_PATH)
    matches = match_rows(inventory, curriculum)
    matched_ids = {m["inventory_id"] for m in matches}
    for inv in inventory:
        if inv["status"] in {"indexed", "discovered", "unmatched", "matched"}:
            inv["status"] = "matched" if inv["inventory_id"] in matched_ids else "unmatched"
    lib.write_csv(lib.MATCHES_PATH, lib.MATCH_FIELDS, matches)
    lib.write_csv(lib.INVENTORY_PATH, lib.INVENTORY_FIELDS, inventory)
    print(f"matches: {len(matches)}; matched files: {len(matched_ids)}; unmatched: {len(inventory) - len(matched_ids)}")


if __name__ == "__main__":
    main()
