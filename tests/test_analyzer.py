"""Unit tests for GradeWise core logic and Tkinter UI navigation smoke test."""

from __future__ import annotations

import tempfile
import tkinter as tk
import unittest
from pathlib import Path

from analyzer import (
    analyze_class,
    analyze_student,
    calculate_average,
    calculate_percentage,
    calculate_total,
    create_sample_students,
    determine_grade,
    determine_pass_fail,
    export_students_csv,
    format_performance_report,
    import_students_csv,
    load_data,
    normalize_config,
    save_data,
    validate_marks,
)
from app import GradeWiseApp


class TestAnalyzerCore(unittest.TestCase):
    """Test core calculations, grading rules, class aggregation, and file I/O."""

    def setUp(self) -> None:
        self.config = normalize_config(None)

    def test_validate_marks_valid_and_invalid(self) -> None:
        subjects = ["Mathematics", "Science"]
        ok, cleaned, errors = validate_marks({"Mathematics": "88.5", "Science": 92}, subjects, 100.0)
        self.assertTrue(ok)
        self.assertEqual(cleaned, {"Mathematics": 88.5, "Science": 92.0})
        self.assertEqual(errors, [])

        ok_bad, _, errors_bad = validate_marks({"Mathematics": "105", "Science": "abc"}, subjects, 100.0)
        self.assertFalse(ok_bad)
        self.assertEqual(len(errors_bad), 2)

    def test_totals_averages_and_percentages(self) -> None:
        marks = {"Mathematics": 90.0, "Science": 80.0, "English": 70.0}
        self.assertEqual(calculate_total(marks), 240.0)
        self.assertEqual(calculate_average(marks), 80.0)
        self.assertEqual(calculate_percentage(240.0, 3, 100.0), 80.0)
        self.assertEqual(calculate_average({}), 0.0)
        self.assertEqual(calculate_percentage(100.0, 0, 100.0), 0.0)

    def test_subject_fail_forces_overall_fail_and_grade_f(self) -> None:
        marks = {
            "Mathematics": 95.0,
            "Science": 92.0,
            "English": 90.0,
            "Computer Science": 94.0,
            "Social Studies": 30.0,
        }
        pct = calculate_percentage(sum(marks.values()), 5, 100.0)
        passed, failed, reason = determine_pass_fail(marks, pct, 40.0, 40.0)
        self.assertFalse(passed)
        self.assertEqual(failed, ["Social Studies"])
        self.assertIn("Social Studies", reason)

        grade, _ = determine_grade(pct, passed, self.config["grade_scale"])
        self.assertEqual(grade, "F")

    def test_grade_boundaries(self) -> None:
        scale = self.config["grade_scale"]
        self.assertEqual(determine_grade(90.0, True, scale)[0], "A+")
        self.assertEqual(determine_grade(80.0, True, scale)[0], "A")
        self.assertEqual(determine_grade(70.0, True, scale)[0], "B")
        self.assertEqual(determine_grade(60.0, True, scale)[0], "C")
        self.assertEqual(determine_grade(40.0, True, scale)[0], "D")

    def test_analyze_student_and_class_metrics(self) -> None:
        samples = create_sample_students()
        analysis = analyze_class(samples, self.config)
        self.assertEqual(analysis["total_students"], 12)
        self.assertEqual(analysis["passed_count"], 10)
        self.assertEqual(analysis["failed_count"], 2)
        self.assertEqual(len(analysis["merit_list"]), 10)
        self.assertEqual(analysis["merit_list"][0]["rank"], 1)
        self.assertEqual(analysis["highest_student"]["name"], "Sneha Nair")

        # Verify class filter works
        class_a = analyze_class(samples, self.config, class_filter="Class 10-A")
        self.assertEqual(class_a["total_students"], 4)
        self.assertEqual(class_a["passed_count"], 4)

        report_text = format_performance_report(analysis, self.config)
        self.assertIn("MERIT LIST", report_text)
        self.assertIn("Sneha Nair", report_text)

    def test_json_and_csv_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            json_path = tmp_dir / "students.json"
            students = create_sample_students()[:3]
            save_data(json_path, students, self.config)
            loaded_students, loaded_cfg = load_data(json_path)
            self.assertEqual(len(loaded_students), 3)
            self.assertEqual(loaded_cfg["school_name"], self.config["school_name"])

            csv_path = tmp_dir / "export.csv"
            evaluated = [analyze_student(s, self.config) for s in loaded_students]
            export_students_csv(csv_path, evaluated, self.config["subjects"])
            imported, warnings = import_students_csv(csv_path, self.config["subjects"], 100.0)
            self.assertEqual(warnings, [])
            self.assertEqual(len(imported), 3)
            self.assertEqual(imported[0]["marks"]["Mathematics"], students[0]["marks"]["Mathematics"])


class TestTkinterAppSmoke(unittest.TestCase):
    """Verify Tkinter GUI builds, navigates all views, toggles theme, and saves data."""

    def test_navigation_and_theme_toggle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_path = Path(tmp) / "students.json"
            try:
                root = tk.Tk()
            except tk.TclError as exc:
                self.skipTest(f"Tk display unavailable in this environment: {exc}")

            root.withdraw()
            try:
                app = GradeWiseApp(root, data_path=data_path)
                for key in ("dashboard", "add_student", "analyze", "records", "reports", "settings"):
                    app.navigate(key)
                    root.update()

                # Add a student through controller and verify persistence
                ok, _ = app.upsert_student(
                    {
                        "roll_no": "999",
                        "name": "Test Student",
                        "class_name": "Class 10-A",
                        "marks": {s: 88.0 for s in app.config["subjects"]},
                    }
                )
                self.assertTrue(ok)
                app.navigate("analyze", roll_no="999")
                root.update()

                # Toggle theme light -> dark -> light
                app.toggle_theme()
                self.assertEqual(app.config["theme"], "dark")
                root.update()

                app.toggle_theme()
                self.assertEqual(app.config["theme"], "light")
                root.update()
            finally:
                root.destroy()


if __name__ == "__main__":
    unittest.main()
