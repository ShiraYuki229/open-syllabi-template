"""Check registry integrity. Exit code 1 on any problem.
Usage:  python tools/verify_registry.py
"""
from __future__ import annotations

import sys

import syllabus_lib as lib


def check() -> list[str]:
    problems = []
    inv = lib.read_csv(lib.INVENTORY_PATH)
    ids = [r["inventory_id"] for r in inv]
    if len(ids) != len(set(ids)):
        problems.append("duplicate inventory_id")
    paths = [r["relative_path"] for r in inv]
    if len(paths) != len(set(paths)):
        problems.append("duplicate relative_path")
    idset = set(ids)
    for r in inv:
        if r["status"] not in lib.INVENTORY_STATUSES:
            problems.append(f"{r['inventory_id']}: bad status {r['status']}")
        if r["format"] != "seed" and not (lib.ROOT / r["relative_path"]).exists():
            problems.append(f"{r['inventory_id']}: file missing {r['relative_path']}")
        if r["managed_path"] and not (lib.MANAGED_DIR / r["managed_path"]).exists():
            problems.append(f"{r['inventory_id']}: managed file missing {r['managed_path']}")
    for m in lib.read_csv(lib.MATCHES_PATH):
        if m["inventory_id"] not in idset:
            problems.append(f"match for unknown {m['inventory_id']}")
    primaries = {}
    for m in lib.read_csv(lib.MATCHES_PATH):
        if m["is_primary"] == "yes":
            primaries[m["inventory_id"]] = primaries.get(m["inventory_id"], 0) + 1
    for k, n in primaries.items():
        if n > 1:
            problems.append(f"{k}: more than one primary match")
    for c in lib.read_csv(lib.CORE_PATH):
        if c["inventory_id"] not in idset:
            problems.append(f"extract for unknown {c['inventory_id']}")
    for g in lib.read_csv(lib.GAPS_PATH):
        if g["inventory_id"] not in idset:
            problems.append(f"gap for unknown {g['inventory_id']}")
    return problems


def main() -> int:
    problems = check()
    for p in problems:
        print("PROBLEM:", p)
    print("registry OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
