"""Core GradeWise analysis logic and persistence helpers.

Demonstrates Python fundamentals for the Week 1 Python assignment:
variables, data types, conditionals, loops, functions, lists, and dictionaries.
"""

from __future__ import annotations

import csv
import json
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from typing import Any

DEFAULT_GRADE_SCALE: list[dict[str, Any]] = [
    {"grade": "A+", "min_pct": 90.0, "remark": "Outstanding Performance"},
    {"grade": "A", "min_pct": 80.0, "remark": "Excellent Work"},
    {"grade": "B", "min_pct": 70.0, "remark": "Very Good"},
    {"grade": "C", "min_pct": 60.0, "remark": "Good / Satisfactory"},
    {"grade": "D", "min_pct": 40.0, "remark": "Pass - Needs Effort"},
    {"grade": "F", "min_pct": 0.0, "remark": "Fail - Needs Improvement"},
]

DEFAULT_SUBJECTS: list[str] = [
    "Mathematics",
    "Science",
    "English",
    "Computer Science",
    "Social Studies",
]

DEFAULT_CONFIG: dict[str, Any] = {
    "school_name": "Sunrise Academy",
    "academic_year": "2025-2026",
    "semester": "First Terminal",
    "max_marks_per_subject": 100.0,
    "pass_mark_per_subject": 40.0,
    "min_overall_percentage": 40.0,
    "subjects": list(DEFAULT_SUBJECTS),
    "grade_scale": deepcopy(DEFAULT_GRADE_SCALE),
    "theme": "light",
    "last_updated": datetime.now().strftime("%Y-%m-%d %I:%M %p"),
}


def create_sample_students() -> list[dict[str, Any]]:
    """Return a realistic starter dataset of 12 student dictionaries."""
    return [
        {
            "roll_no": "101",
            "name": "Aarav Sharma",
            "class_name": "Class 10-A",
            "marks": {
                "Mathematics": 94.0,
                "Science": 91.0,
                "English": 88.0,
                "Computer Science": 97.0,
                "Social Studies": 85.0,
            },
        },
        {
            "roll_no": "102",
            "name": "Priya Patel",
            "class_name": "Class 10-A",
            "marks": {
                "Mathematics": 86.0,
                "Science": 89.0,
                "English": 92.0,
                "Computer Science": 84.0,
                "Social Studies": 90.0,
            },
        },
        {
            "roll_no": "103",
            "name": "Rohan Verma",
            "class_name": "Class 10-A",
            "marks": {
                "Mathematics": 58.0,
                "Science": 64.0,
                "English": 71.0,
                "Computer Science": 75.0,
                "Social Studies": 66.0,
            },
        },
        {
            "roll_no": "104",
            "name": "Ananya Iyer",
            "class_name": "Class 10-A",
            "marks": {
                "Mathematics": 78.0,
                "Science": 82.0,
                "English": 85.0,
                "Computer Science": 80.0,
                "Social Studies": 76.0,
            },
        },
        {
            "roll_no": "105",
            "name": "Kabir Mehta",
            "class_name": "Class 10-B",
            "marks": {
                "Mathematics": 34.0,
                "Science": 48.0,
                "English": 56.0,
                "Computer Science": 62.0,
                "Social Studies": 51.0,
            },
        },
        {
            "roll_no": "106",
            "name": "Sneha Nair",
            "class_name": "Class 10-B",
            "marks": {
                "Mathematics": 91.0,
                "Science": 95.0,
                "English": 89.0,
                "Computer Science": 94.0,
                "Social Studies": 92.0,
            },
        },
        {
            "roll_no": "107",
            "name": "Vikram Singh",
            "class_name": "Class 10-B",
            "marks": {
                "Mathematics": 67.0,
                "Science": 61.0,
                "English": 64.0,
                "Computer Science": 72.0,
                "Social Studies": 59.0,
            },
        },
        {
            "roll_no": "108",
            "name": "Meera Reddy",
            "class_name": "Class 10-B",
            "marks": {
                "Mathematics": 73.0,
                "Science": 77.0,
                "English": 81.0,
                "Computer Science": 79.0,
                "Social Studies": 74.0,
            },
        },
        {
            "roll_no": "109",
            "name": "Devansh Joshi",
            "class_name": "Class 10-C",
            "marks": {
                "Mathematics": 44.0,
                "Science": 36.0,
                "English": 49.0,
                "Computer Science": 54.0,
                "Social Studies": 42.0,
            },
        },
        {
            "roll_no": "110",
            "name": "Ishita Gupta",
            "class_name": "Class 10-C",
            "marks": {
                "Mathematics": 84.0,
                "Science": 86.0,
                "English": 88.0,
                "Computer Science": 91.0,
                "Social Studies": 82.0,
            },
        },
        {
            "roll_no": "111",
            "name": "Arjun Malhotra",
            "class_name": "Class 10-C",
            "marks": {
                "Mathematics": 55.0,
                "Science": 59.0,
                "English": 63.0,
                "Computer Science": 68.0,
                "Social Studies": 57.0,
            },
        },
        {
            "roll_no": "112",
            "name": "Diya Kulkarni",
            "class_name": "Class 10-C",
            "marks": {
                "Mathematics": 79.0,
                "Science": 74.0,
                "English": 77.0,
                "Computer Science": 83.0,
                "Social Studies": 75.0,
            },
        },
    ]


def normalize_config(raw_config: dict[str, Any] | None) -> dict[str, Any]:
    """Merge partial settings with defaults and sanitize numeric bounds."""
    config = deepcopy(DEFAULT_CONFIG)
    if raw_config:
        for key, value in raw_config.items():
            if value is not None:
                config[key] = deepcopy(value)

    subjects = [str(s).strip() for s in config.get("subjects", []) if str(s).strip()]
    config["subjects"] = subjects if subjects else list(DEFAULT_SUBJECTS)

    max_marks = float(config.get("max_marks_per_subject", 100.0))
    config["max_marks_per_subject"] = max(1.0, max_marks)

    pass_mark = float(config.get("pass_mark_per_subject", 40.0))
    config["pass_mark_per_subject"] = max(0.0, min(pass_mark, config["max_marks_per_subject"]))

    min_pct = float(config.get("min_overall_percentage", 40.0))
    config["min_overall_percentage"] = max(0.0, min(min_pct, 100.0))

    scale = config.get("grade_scale") or deepcopy(DEFAULT_GRADE_SCALE)
    config["grade_scale"] = sorted(scale, key=lambda item: float(item["min_pct"]), reverse=True)
    return config


def validate_marks(
    raw_marks: dict[str, Any],
    subjects: list[str],
    max_marks: float = 100.0,
) -> tuple[bool, dict[str, float], list[str]]:
    """Validate and convert subject mark inputs to floats within [0, max_marks]."""
    cleaned: dict[str, float] = {}
    errors: list[str] = []

    for subject in subjects:
        value = raw_marks.get(subject, "")
        if value is None or str(value).strip() == "":
            errors.append(f"{subject}: mark is required.")
            continue
        try:
            numeric = float(value)
        except (TypeError, ValueError):
            errors.append(f"{subject}: '{value}' is not a valid number.")
            continue

        if numeric < 0.0 or numeric > max_marks:
            errors.append(f"{subject}: mark must be between 0 and {max_marks:g}.")
            continue

        cleaned[subject] = round(numeric, 2)

    return len(errors) == 0, cleaned, errors


def calculate_total(marks: dict[str, float]) -> float:
    """Calculate the total marks across all subjects using a loop."""
    total = 0.0
    for score in marks.values():
        total += float(score)
    return round(total, 2)


def calculate_average(marks: dict[str, float]) -> float:
    """Calculate the average mark per subject."""
    if not marks:
        return 0.0
    return round(calculate_total(marks) / len(marks), 2)


def calculate_percentage(total: float, num_subjects: int, max_marks_per_subject: float) -> float:
    """Calculate percentage score from total marks and maximum possible marks."""
    max_total = num_subjects * max_marks_per_subject
    if max_total <= 0.0:
        return 0.0
    return round((total / max_total) * 100.0, 2)


def evaluate_subject_status(marks: dict[str, float], pass_mark: float) -> tuple[bool, list[str]]:
    """Return whether all subjects meet pass_mark and list any failed subjects."""
    failed_subjects: list[str] = []
    for subject, score in marks.items():
        if float(score) < pass_mark:
            failed_subjects.append(subject)
    return len(failed_subjects) == 0, failed_subjects


def determine_pass_fail(
    marks: dict[str, float],
    percentage: float,
    pass_mark_per_subject: float,
    min_overall_percentage: float,
) -> tuple[bool, list[str], str]:
    """Determine final Pass/Fail status and a human-readable explanation."""
    all_subjects_passed, failed_subjects = evaluate_subject_status(marks, pass_mark_per_subject)

    if not all_subjects_passed:
        reason = f"Below {pass_mark_per_subject:g} in: {', '.join(failed_subjects)}"
        return False, failed_subjects, reason

    if percentage < min_overall_percentage:
        reason = f"Overall {percentage:.1f}% is below {min_overall_percentage:g}%"
        return False, failed_subjects, reason

    return True, failed_subjects, "Cleared all subjects & overall criteria"


def determine_grade(
    percentage: float,
    passed: bool,
    grade_scale: list[dict[str, Any]] | None = None,
) -> tuple[str, str]:
    """Determine letter grade and performance remark based on percentage and pass status."""
    scale = grade_scale or DEFAULT_GRADE_SCALE
    if not passed:
        for entry in scale:
            if entry["grade"] == "F":
                return "F", str(entry.get("remark", "Fail - Needs Improvement"))
        return "F", "Fail - Needs Improvement"

    ordered = sorted(scale, key=lambda item: float(item["min_pct"]), reverse=True)
    for entry in ordered:
        if entry["grade"] != "F" and percentage >= float(entry["min_pct"]):
            return str(entry["grade"]), str(entry.get("remark", ""))
    return "D", "Pass"


def analyze_student(student: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    """Analyze a single student's marks dictionary and return computed metrics."""
    subjects: list[str] = config["subjects"]
    max_per_subj = float(config["max_marks_per_subject"])
    pass_mark = float(config["pass_mark_per_subject"])
    min_overall = float(config["min_overall_percentage"])
    grade_scale = config["grade_scale"]

    raw_marks = student.get("marks", {})
    subject_marks: dict[str, float] = {}
    for subj in subjects:
        subject_marks[subj] = round(float(raw_marks.get(subj, 0.0)), 2)

    total = calculate_total(subject_marks)
    average = calculate_average(subject_marks)
    max_total = round(len(subjects) * max_per_subj, 2)
    percentage = calculate_percentage(total, len(subjects), max_per_subj)
    passed, failed_subjects, status_reason = determine_pass_fail(
        subject_marks, percentage, pass_mark, min_overall
    )
    grade, remark = determine_grade(percentage, passed, grade_scale)

    strongest: tuple[str, float] | None = None
    weakest: tuple[str, float] | None = None
    if subject_marks:
        strongest_subj = max(subject_marks, key=lambda s: subject_marks[s])
        weakest_subj = min(subject_marks, key=lambda s: subject_marks[s])
        strongest = (strongest_subj, subject_marks[strongest_subj])
        weakest = (weakest_subj, subject_marks[weakest_subj])

    return {
        "roll_no": str(student.get("roll_no", "")).strip(),
        "name": str(student.get("name", "")).strip(),
        "class_name": str(student.get("class_name", "General")).strip() or "General",
        "marks": subject_marks,
        "total": total,
        "max_total": max_total,
        "average": average,
        "percentage": percentage,
        "passed": passed,
        "status": "Pass" if passed else "Fail",
        "status_reason": status_reason,
        "failed_subjects": failed_subjects,
        "grade": grade,
        "remark": remark,
        "strongest_subject": strongest,
        "weakest_subject": weakest,
    }


def analyze_class(
    students: list[dict[str, Any]],
    config: dict[str, Any],
    class_filter: str | None = None,
) -> dict[str, Any]:
    """Compute aggregate analytics, merit list, subject stats, and focus areas."""
    subjects: list[str] = config["subjects"]
    max_per_subj = float(config["max_marks_per_subject"])
    pass_mark = float(config["pass_mark_per_subject"])

    filtered_input = [
        s
        for s in students
        if not class_filter
        or class_filter == "All Classes"
        or s.get("class_name", "General") == class_filter
    ]

    evaluated = [analyze_student(student, config) for student in filtered_input]

    # Sort descending by percentage, then total, then name ascending
    ranked = sorted(
        evaluated,
        key=lambda item: (-item["percentage"], -item["total"], item["name"].lower()),
    )

    merit_rank = 1
    merit_list: list[dict[str, Any]] = []
    for index, record in enumerate(ranked, start=1):
        record["overall_order"] = index
        if record["passed"]:
            record["rank"] = merit_rank
            merit_list.append(record)
            merit_rank += 1
        else:
            record["rank"] = None

    total_students = len(evaluated)
    passed_count = sum(1 for item in evaluated if item["passed"])
    failed_count = total_students - passed_count
    pass_rate = round((passed_count / total_students) * 100.0, 1) if total_students else 0.0

    class_avg_pct = (
        round(sum(item["percentage"] for item in evaluated) / total_students, 1)
        if total_students
        else 0.0
    )
    class_avg_total = (
        round(sum(item["total"] for item in evaluated) / total_students, 1)
        if total_students
        else 0.0
    )

    highest_student = ranked[0] if ranked else None
    lowest_student = ranked[-1] if ranked else None

    # Grade distribution ordered from A+ down to F
    grade_order = [entry["grade"] for entry in config["grade_scale"]]
    grade_distribution: dict[str, int] = {grade: 0 for grade in grade_order}
    for item in evaluated:
        grade = item["grade"]
        grade_distribution[grade] = grade_distribution.get(grade, 0) + 1

    # Subject-wise stats
    subject_stats: dict[str, dict[str, Any]] = {}
    for subj in subjects:
        scores = [item["marks"][subj] for item in evaluated]
        if scores:
            avg_mark = round(sum(scores) / len(scores), 1)
            avg_pct = round((avg_mark / max_per_subj) * 100.0, 1) if max_per_subj else 0.0
            subj_pass = sum(1 for sc in scores if sc >= pass_mark)
            subj_pass_rate = round((subj_pass / len(scores)) * 100.0, 1)
            highest = max(scores)
            lowest = min(scores)
        else:
            avg_mark = avg_pct = subj_pass_rate = highest = lowest = 0.0
            subj_pass = 0

        subject_stats[subj] = {
            "subject": subj,
            "avg_mark": avg_mark,
            "avg_pct": avg_pct,
            "pass_count": subj_pass,
            "total_count": len(scores),
            "pass_rate": subj_pass_rate,
            "highest": round(highest, 1),
            "lowest": round(lowest, 1),
        }

    # Class-wise performance across all input students (or filtered)
    class_groups: dict[str, list[dict[str, Any]]] = {}
    for item in evaluated:
        cls = item["class_name"]
        class_groups.setdefault(cls, []).append(item)

    class_stats: dict[str, dict[str, Any]] = {}
    for cls, items in sorted(class_groups.items()):
        cls_total = len(items)
        cls_pass = sum(1 for x in items if x["passed"])
        class_stats[cls] = {
            "class_name": cls,
            "student_count": cls_total,
            "pass_count": cls_pass,
            "pass_rate": round((cls_pass / cls_total) * 100.0, 1) if cls_total else 0.0,
            "avg_pct": round(sum(x["percentage"] for x in items) / cls_total, 1) if cls_total else 0.0,
        }

    # Focus areas: weakest subjects sorted ascending by avg_pct
    focus_subjects = sorted(subject_stats.values(), key=lambda st: st["avg_pct"])
    at_risk_students = [
        item for item in ranked if not item["passed"] or item["percentage"] < 60.0
    ]

    return {
        "evaluated": evaluated,
        "ranked": ranked,
        "merit_list": merit_list,
        "total_students": total_students,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "pass_rate": pass_rate,
        "class_average_pct": class_avg_pct,
        "class_average_total": class_avg_total,
        "highest_student": highest_student,
        "lowest_student": lowest_student,
        "grade_distribution": grade_distribution,
        "subject_stats": subject_stats,
        "class_stats": class_stats,
        "focus_subjects": focus_subjects,
        "at_risk_students": at_risk_students,
    }


def get_available_classes(students: list[dict[str, Any]]) -> list[str]:
    """Return sorted unique class names present in the student list."""
    classes = {str(s.get("class_name", "General")).strip() or "General" for s in students}
    return sorted(classes)


def format_performance_report(analysis: dict[str, Any], config: dict[str, Any], title: str = "Academic Performance Report") -> str:
    """Build a structured, readable plain-text performance report."""
    max_total = len(config["subjects"]) * float(config["max_marks_per_subject"])
    lines: list[str] = [
        "=" * 72,
        f"{config['school_name'].upper()} — {title.upper()}",
        f"Academic Year: {config['academic_year']}  |  Term: {config['semester']}",
        f"Generated by GradeWise  |  {datetime.now().strftime('%Y-%m-%d %I:%M %p')}",
        "=" * 72,
        "",
        "1. OVERALL SUMMARY",
        "-" * 72,
        f"  Total Students Evaluated : {analysis['total_students']}",
        f"  Passed / Failed          : {analysis['passed_count']} Passed / {analysis['failed_count']} Failed",
        f"  Pass Percentage          : {analysis['pass_rate']:.1f}%",
        f"  Class Average            : {analysis['class_average_pct']:.1f}% ({analysis['class_average_total']:.1f} / {max_total:g})",
    ]

    top = analysis.get("highest_student")
    if top:
        lines.append(
            f"  Top Performer            : {top['name']} (Roll {top['roll_no']}) — {top['percentage']:.1f}% [{top['grade']}]"
        )

    lines.extend(["", "2. SUBJECT-WISE PERFORMANCE", "-" * 72])
    lines.append(f"  {'Subject':<22} {'Avg Score':>10} {'Avg %':>8} {'Pass Rate':>10} {'High/Low':>12}")
    for subj, stats in analysis["subject_stats"].items():
        hi_lo = f"{stats['highest']:g}/{stats['lowest']:g}"
        lines.append(
            f"  {subj:<22} {stats['avg_mark']:>10.1f} {stats['avg_pct']:>7.1f}% {stats['pass_rate']:>9.1f}% {hi_lo:>12}"
        )

    lines.extend(["", "3. GRADE DISTRIBUTION", "-" * 72])
    dist_parts = [f"{g}: {count}" for g, count in analysis["grade_distribution"].items()]
    lines.append("  " + "   |   ".join(dist_parts))

    lines.extend(["", "4. MERIT LIST (PASSED STUDENTS)", "-" * 72])
    if analysis["merit_list"]:
        lines.append(f"  {'Rank':<6} {'Roll':<8} {'Name':<22} {'Class':<12} {'Total':>9} {'Pct':>8} {'Grade':>6}")
        for rec in analysis["merit_list"]:
            total_str = f"{rec['total']:g}/{rec['max_total']:g}"
            lines.append(
                f"  #{rec['rank']:<5} {rec['roll_no']:<8} {rec['name']:<22} {rec['class_name']:<12} "
                f"{total_str:>9} {rec['percentage']:>7.1f}% {rec['grade']:>6}"
            )
    else:
        lines.append("  No passing students found for the selected filter.")

    lines.extend(["", "5. FOCUS AREAS / STUDENTS NEEDING IMPROVEMENT", "-" * 72])
    if analysis["at_risk_students"]:
        for rec in analysis["at_risk_students"]:
            lines.append(
                f"  - {rec['name']} (Roll {rec['roll_no']}, {rec['class_name']}): "
                f"{rec['percentage']:.1f}% [{rec['status']}] — {rec['status_reason']}"
            )
    else:
        lines.append("  All students are performing above 60% with no failures.")

    lines.append("=" * 72)
    return "\n".join(lines)


def load_data(data_path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Load students and configuration from JSON, creating sample data if missing."""
    if not data_path.exists():
        students = create_sample_students()
        config = normalize_config(None)
        save_data(data_path, students, config)
        return students, config

    with data_path.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)

    config = normalize_config(payload.get("config"))
    students = payload.get("students", [])
    if not isinstance(students, list):
        students = create_sample_students()
    return students, config


def save_data(data_path: Path, students: list[dict[str, Any]], config: dict[str, Any]) -> None:
    """Persist students and configuration cleanly to a JSON file."""
    data_path.parent.mkdir(parents=True, exist_ok=True)
    config_to_save = deepcopy(config)
    config_to_save["last_updated"] = datetime.now().strftime("%Y-%m-%d %I:%M %p")
    payload = {
        "config": config_to_save,
        "students": students,
    }
    with data_path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)


def export_students_csv(csv_path: Path, evaluated_students: list[dict[str, Any]], subjects: list[str]) -> None:
    """Export evaluated student records to CSV."""
    fieldnames = ["Roll No", "Name", "Class", *subjects, "Total", "Max Total", "Percentage", "Grade", "Status"]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for rec in evaluated_students:
            row: dict[str, Any] = {
                "Roll No": rec["roll_no"],
                "Name": rec["name"],
                "Class": rec["class_name"],
                "Total": rec["total"],
                "Max Total": rec["max_total"],
                "Percentage": rec["percentage"],
                "Grade": rec["grade"],
                "Status": rec["status"],
            }
            for subj in subjects:
                row[subj] = rec["marks"].get(subj, 0.0)
            writer.writerow(row)


def import_students_csv(
    csv_path: Path,
    subjects: list[str],
    max_marks: float = 100.0,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Import student records from a CSV file, returning valid records and warnings."""
    imported: list[dict[str, Any]] = []
    warnings: list[str] = []

    with csv_path.open("r", newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            return [], ["CSV file appears to be empty."]

        field_map = {name.strip().lower(): name for name in reader.fieldnames}
        roll_col = field_map.get("roll no") or field_map.get("roll_no") or field_map.get("id")
        name_col = field_map.get("name") or field_map.get("student name")
        class_col = field_map.get("class") or field_map.get("class_name") or field_map.get("section")

        if not roll_col or not name_col:
            return [], ["CSV must contain 'Roll No' and 'Name' columns."]

        for row_num, row in enumerate(reader, start=2):
            roll_no = str(row.get(roll_col, "")).strip()
            name = str(row.get(name_col, "")).strip()
            class_name = str(row.get(class_col, "Class 10-A")).strip() if class_col else "Class 10-A"
            if not roll_no or not name:
                warnings.append(f"Row {row_num}: skipped due to missing Roll No or Name.")
                continue

            raw_marks: dict[str, Any] = {}
            for subj in subjects:
                col_key = field_map.get(subj.lower())
                raw_marks[subj] = row.get(col_key, 0) if col_key else 0

            is_valid, cleaned_marks, errors = validate_marks(raw_marks, subjects, max_marks)
            if not is_valid:
                warnings.append(f"Row {row_num} ({name}): " + "; ".join(errors))
                continue

            imported.append(
                {
                    "roll_no": roll_no,
                    "name": name,
                    "class_name": class_name or "Class 10-A",
                    "marks": cleaned_marks,
                }
            )

    return imported, warnings
