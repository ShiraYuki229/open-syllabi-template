"""Parse Markdown syllabi into extract rows and compute per-field gap tags."""
from __future__ import annotations

import re

import syllabus_lib as lib

KEY_ALIASES = {
    "program": "program",
    "curriculum year": "curriculum_year_doc",
    "prepared by": "prepared_by",
    "approved by": "approved_by",
    "prerequisite": "prerequisite",
    "prerequisites": "prerequisite",
    "co-requisite": "co_requisite",
    "co-requisites": "co_requisite",
    "credit units": "credit_units",
    "credit hours": "credit_hours",
}
EMPTY_VALUES = {"", "n/a", "na", "-", "tbd"}
TITLE_RE = re.compile(r"^#\s+([A-Z0-9-]+)\s*(?:[—–:-]+)\s*(.+?)\s*$")
MODULE_RE = re.compile(r"^\s*(\d)\.\s*(.+?)(?:\s*\|\s*lecture:\s*([\d.]+))?(?:\s*\|\s*lab:\s*([\d.]+))?\s*$", re.I)
OUTCOME_RE = re.compile(r"^\s*(\d)\.\s*(.+?)\s*$")


def _clean(value: str) -> str:
    value = value.strip()
    return "" if value.lower() in EMPTY_VALUES else value


def parse_markdown_syllabus(text: str) -> dict:
    """Table-aware in spirit: reads only what the file states. Nothing is invented."""
    out = {field: "" for field in lib.CORE_FIELDS}
    section = ""
    description: list[str] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        title = TITLE_RE.match(line)
        if title:
            out["course_code"], out["course_title"] = title.group(1), title.group(2)
            continue
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        if not section:
            kv = re.match(r"^\s*[-*]?\s*([A-Za-z -]+?)\s*:\s*(.*)$", line)
            if kv and kv.group(1).strip().lower() in KEY_ALIASES:
                key = KEY_ALIASES[kv.group(1).strip().lower()]
                if key != "program":
                    out[key] = _clean(kv.group(2))
            continue
        if section == "course description":
            if line.strip():
                description.append(line.strip())
        elif section == "course outcomes":
            m = OUTCOME_RE.match(line)
            if m and 1 <= int(m.group(1)) <= 3:
                out[f"course_outcome_{m.group(1)}"] = m.group(2)
        elif section == "modules":
            m = MODULE_RE.match(line)
            if m and 1 <= int(m.group(1)) <= 3:
                n = m.group(1)
                out[f"module_{n}_title"] = m.group(2).strip()
                out[f"m{n}_lecture_hrs"] = m.group(3) or ""
                out[f"m{n}_lab_hrs"] = m.group(4) or ""
    out["course_description"] = " ".join(description)
    return out


def field_status(field: str, value: str) -> str:
    if not value.strip():
        return "missing"
    if field == "course_description" and len(value.strip()) < lib.MIN_DESCRIPTION_CHARS:
        return "partial"
    return "present"


def compute_gaps(core: dict, tags: dict | None = None, today: str = "") -> list[dict]:
    """One gap row per checklist field. tags maps field -> provenance (from_curriculum / from_lineage)."""
    tags = tags or {}
    rows = []
    for field, severity in lib.SEVERITY.items():
        value = core.get(field, "") or ""
        status = tags.get(field) or field_status(field, value)
        rows.append({
            "inventory_id": core["inventory_id"], "field_id": field, "status": status,
            "severity": severity, "notes": "", "checked_at": today,
        })
    return rows


def count_gaps(gaps: list[dict]) -> tuple[int, int]:
    open_status = {"missing", "partial", "conflict"}
    core = sum(1 for g in gaps if g["severity"] == "core" and g["status"] in open_status)
    required = sum(1 for g in gaps if g["severity"] == "required" and g["status"] in open_status)
    return core, required
