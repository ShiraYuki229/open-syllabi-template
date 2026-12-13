"""Scan archive/ and register every syllabus file in registry/syllabus_inventory.csv.

IDs are stable: a path that was already registered keeps its inventory_id.
Usage:  python tools/build_syllabus_inventory.py
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import syllabus_lib as lib

SUPPORTED = {".md": "md", ".docx": "docx", ".pdf": "pdf", ".txt": "txt"}


def is_noise(path: Path) -> bool:
    return path.name.startswith("~$") or path.name.startswith(".") or path.name.lower() == "readme.md"


def build_rows(archive: Path, existing: list[dict], programs: set[str], today: str) -> list[dict]:
    by_path = {row["relative_path"]: row for row in existing}
    next_id = 1 + max((int(r["inventory_id"].split("-")[1]) for r in existing), default=0)
    rows = {row["relative_path"]: dict(row) for row in existing}
    for path in sorted(archive.rglob("*")):
        if not path.is_file() or is_noise(path):
            continue
        rel = path.relative_to(lib.ROOT).as_posix()
        if rel in by_path:
            continue
        parts = path.relative_to(archive).parts
        program = parts[0] if len(parts) > 1 and parts[0] in programs else ""
        rows[rel] = {
            "inventory_id": f"INV-{next_id:06d}",
            "relative_path": rel,
            "file_name": path.name,
            "format": SUPPORTED.get(path.suffix.lower(), "other"),
            "program_guess": program,
            "code_guess": lib.guess_code(path.name),
            "title_guess": "",
            "cohort_folder": parts[0] if len(parts) > 1 else "",
            "status": "indexed",
            "managed_path": "",
            "notes": "",
            "last_reviewed": today,
            "content_hash": "",
        }
        next_id += 1
    return sorted(rows.values(), key=lambda r: r["inventory_id"])


def main() -> None:
    curriculum = lib.load_curriculum()
    programs = {row["Program"] for row in curriculum}
    existing = lib.read_csv(lib.INVENTORY_PATH)
    rows = build_rows(lib.ARCHIVE_DIR, existing, programs, dt.date.today().isoformat())
    lib.write_csv(lib.INVENTORY_PATH, lib.INVENTORY_FIELDS, rows)
    print(f"inventory rows: {len(rows)} (new: {len(rows) - len(existing)})")


if __name__ == "__main__":
    main()
