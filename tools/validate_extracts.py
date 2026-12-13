"""Report required and core gaps across extracts. Exit code 1 if a required field is open.
Usage:  python tools/validate_extracts.py
"""
from __future__ import annotations

import sys

import syllabus_lib as lib

OPEN = {"missing", "partial", "conflict"}


def main() -> int:
    gaps = lib.read_csv(lib.GAPS_PATH)
    cores = {r["inventory_id"]: r for r in lib.read_csv(lib.CORE_PATH)}
    open_required = [g for g in gaps if g["severity"] == "required" and g["status"] in OPEN]
    open_core = [g for g in gaps if g["severity"] == "core" and g["status"] in OPEN]
    print(f"extract rows: {len(cores)}  open required: {len(open_required)}  open core: {len(open_core)}")
    for g in open_required + open_core:
        row = cores.get(g["inventory_id"], {})
        print(f"  [{g['severity']}] {g['inventory_id']} {row.get('code', '?')}: {g['field_id']} is {g['status']}")
    return 1 if open_required else 0


if __name__ == "__main__":
    sys.exit(main())
