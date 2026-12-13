"""Shared helpers for the Open Syllabi Template tools (standard library only)."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CURRICULUM_PATH = ROOT / "curriculum" / "sample_curriculum.csv"
POLICY_PATH = ROOT / "config" / "policy.json"
INVENTORY_PATH = ROOT / "registry" / "syllabus_inventory.csv"
MATCHES_PATH = ROOT / "registry" / "syllabus_matches.csv"
ASSIGNMENTS_PATH = ROOT / "registry" / "faculty_assignments.csv"
TARGETS_PATH = ROOT / "registry" / "priority_targets.csv"
CORE_PATH = ROOT / "registry" / "extracts" / "syllabus_extract_core.csv"
GAPS_PATH = ROOT / "registry" / "extracts" / "syllabus_extract_gaps.csv"
PRIORITY_PATH = ROOT / "trackers" / "priority-courses.csv"
ARCHIVE_DIR = ROOT / "archive"
MANAGED_DIR = ROOT / "managed"

INVENTORY_FIELDS = [
    "inventory_id", "relative_path", "file_name", "format", "program_guess",
    "code_guess", "title_guess", "cohort_folder", "status", "managed_path",
    "notes", "last_reviewed", "content_hash",
]
MATCH_FIELDS = [
    "inventory_id", "program", "curriculum_year", "code", "title", "year", "term",
    "match_confidence", "match_method", "is_primary",
]
ASSIGNMENT_FIELDS = ["program", "curriculum_year", "code_pattern", "prepared_by", "notes"]
TARGET_FIELDS = ["inventory_id", "program", "curriculum_year", "code", "title"]
PRIORITY_FIELDS = [
    "Code", "Title", "Program", "Curriculum Year", "Year Level", "Term",
    "Slot Due", "Slot Status", "Status", "Notes",
]

INVENTORY_STATUSES = {
    "discovered", "indexed", "matched", "unmatched", "extract-ready", "extracted",
    "active", "superseded", "duplicate", "ignore",
}
HOLD_STATUSES = {
    "getting_from_faculty", "not_yet_offered", "needs_content", "needs_rematch",
    "needs_code_resolve",
}

CORE_FIELDS = [
    "course_code", "course_title", "curriculum_year_doc", "prepared_by", "approved_by",
    "prerequisite", "co_requisite", "credit_units", "credit_hours", "course_description",
    "course_outcome_1", "course_outcome_2", "course_outcome_3",
    "module_1_title", "module_2_title", "module_3_title",
    "m1_lecture_hrs", "m2_lecture_hrs", "m3_lecture_hrs",
    "m1_lab_hrs", "m2_lab_hrs", "m3_lab_hrs",
]
CORE_META = [
    "inventory_id", "program", "curriculum_year", "code", "title", "source_path",
    "source_format", "extracted_at", "extract_method", "extract_confidence",
    "gap_count_core", "gap_count_required",
]
CORE_CSV_FIELDS = CORE_META + CORE_FIELDS
GAP_CSV_FIELDS = ["inventory_id", "field_id", "status", "severity", "notes", "checked_at"]

SEVERITY = {
    "course_code": "required", "course_title": "required",
    "course_description": "required", "course_outcome_1": "required",
    "curriculum_year_doc": "core", "prepared_by": "core", "approved_by": "core",
    "prerequisite": "core", "co_requisite": "core", "credit_units": "core",
    "course_outcome_2": "core", "course_outcome_3": "core",
    "module_1_title": "core", "module_2_title": "core", "module_3_title": "core",
}
# Fields that may be filled from the curriculum row (identity / structure only).
FROM_CURRICULUM = {"course_code", "course_title", "prerequisite", "co_requisite", "credit_units"}
# Fields that may be filled from a title-matched peer extract (narrative content).
FROM_LINEAGE = {
    "course_description", "course_outcome_1", "course_outcome_2", "course_outcome_3",
    "module_1_title", "module_2_title", "module_3_title",
}
MIN_DESCRIPTION_CHARS = 40


# ---------------------------------------------------------------- CSV / JSON

def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})


def load_policy() -> dict:
    with POLICY_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def load_curriculum() -> list[dict]:
    return read_csv(CURRICULUM_PATH)


# ---------------------------------------------------------------- identity

CODE_RE = re.compile(r"^([A-Z]{2,5}\d{2,3}[A-Z]?(?:-\d+[A-Z]?)?)")
VERSION_SUFFIX_RE = re.compile(r"-\d+[A-Z]?$")


def guess_code(file_name: str) -> str:
    """Parse a course code from a file name such as ENG101-2_Syllabus.md."""
    match = CODE_RE.match(file_name.strip().upper())
    return match.group(1) if match else ""


def code_family(code: str) -> str:
    """Strip a trailing version suffix: ENG101-2 -> ENG101 (ENG110L stays)."""
    return VERSION_SUFFIX_RE.sub("", code.strip().upper())


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def titles_match(a: str, b: str) -> bool:
    """Title gate: family fallback only when titles agree after normalizing."""
    return bool(norm(a)) and norm(a) == norm(b)


def caretaker_ok(cell: str, label: str, include_shared: bool = False) -> bool:
    cell = (cell or "").strip()
    if cell == label:
        return True
    return include_shared and label in [p.strip() for p in cell.split("/")]


def to_float(value, default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return default


def fmt_num(value: float) -> str:
    return f"{value:.1f}"


# ---------------------------------------------------------------- hours rule

def is_lab_row(row: dict) -> bool:
    lec = to_float(row.get("Lec Hrs"))
    lab = to_float(row.get("Lab Hrs"))
    if lab > 0 and lec == 0:
        return True
    return row.get("Code", "").upper().rstrip("-0123456789").endswith("L") and lec == 0


def generated_hours(units: float, is_lab: bool, policy: dict) -> tuple[float, float]:
    """Weekly (lecture, lab) hours for generated syllabi. Curriculum is never rewritten."""
    lec_per_unit = float(policy["hours_per_lecture_unit"])
    lab_per_unit = lec_per_unit * float(policy["lab_multiplier"])
    return (0.0, units * lab_per_unit) if is_lab else (units * lec_per_unit, 0.0)


# ---------------------------------------------------------------- templates

def render_template(text: str, mapping: dict) -> str:
    """Replace {{KEY}} placeholders; an unknown key is an error (never silently blank)."""
    def sub(match: re.Match) -> str:
        key = match.group(1)
        if key not in mapping:
            raise KeyError(f"template placeholder without value: {key}")
        return str(mapping[key])
    return re.sub(r"\{\{([A-Z0-9_]+)\}\}", sub, text)


_LATEX_MAP = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}


def latex_escape(text: str) -> str:
    return "".join(_LATEX_MAP.get(ch, ch) for ch in (text or ""))
