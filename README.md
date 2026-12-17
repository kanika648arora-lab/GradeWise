# GradeWise — Student Performance & Grade Management (Python + Tkinter)

**GradeWise** is a modern desktop student grade analysis application built in Python using **Tkinter** (zero external dependencies) for the **Week 1 Python Assignment**.

## Assignment Objectives Covered

- **Variables & Data Types**: Numeric mark validation (`float`), student metadata (`str`), pass/fail flags (`bool`), and configuration constants.
- **Conditionals**: Subject-level and overall percentage pass/fail evaluation, grade assignment (`A+` through `F`), and input range validation.
- **Loops**: Iterating over student records and subject dictionaries to compute totals, averages, subject analytics, class summaries, and CSV imports/exports.
- **Functions**: Modular, pure Python logic decoupled in `analyzer.py` (`calculate_total`, `calculate_average`, `calculate_percentage`, `determine_pass_fail`, `determine_grade`, `analyze_student`, `analyze_class`).
- **Lists & Dictionaries**: Student records (`list[dict]`), per-student subject mark maps (`dict[str, float]`), grade scales, and aggregated analytics dictionaries.

## Key Features

1. **Dashboard**: KPI stat cards (Total Students, Class Average, Pass Percentage, Highest Score), Quick Actions, System Info, Focus Areas (weakest subjects & at-risk students), Top Performers merit preview, Subject-wise Performance bars, Class-wise pass rates, and a Grade Distribution chart.
2. **Add / Edit Student & Marks Entry**: Dynamic subject mark inputs with instant validation and a **Live Grade Preview** panel that calculates totals, percentage, grade, and pass/fail reason as you type.
3. **Analyze Results**: Individual student report cards with class rank, strongest/weakest subjects, and a Canvas bar chart comparing student scores against the class average and passing threshold.
4. **Student Records**: Live search, filters (Class, Status, Grade), column sorting, edit/delete actions, and CSV import/export.
5. **Reports**: Full academic summary report, Merit List leaderboard, and At-Risk/Remedial list with `.txt`, `.csv`, and clipboard export.
6. **Settings & Themes**: Switch between **Light Mode** and **Dark Mode**, customize institution metadata, passing rules, and subject lists. Persisted locally in `data/students.json`.

## Project Structure

```text
student-grade-analyzer/
├── app.py                  # GradeWise Tkinter shell, sidebar navigation, app controller
├── analyzer.py             # Core Python calculation, grading, report, and CSV/JSON logic
├── theme.py                # Light & Dark color palettes, fonts, and ttk styling
├── ui/
│   ├── components.py       # Custom Canvas rounded buttons, progress bars, KPI cards, charts
│   ├── dashboard_view.py   # Overview dashboard
│   ├── add_student_view.py # Add/Edit student & live marks preview
│   ├── analyze_view.py     # Individual report card & comparison chart
│   ├── records_view.py     # Searchable CRUD table & CSV import/export
│   ├── reports_view.py     # Performance report, Merit List, At-Risk list
│   └── settings_view.py    # Theme switcher, grading rules, subjects, sample reset
├── data/
│   └── students.json       # Auto-generated starter dataset (12 students)
├── tests/
│   └── test_analyzer.py    # Unit tests + Tkinter navigation smoke test
└── README.md
```

## How to Run

Make sure Python 3.10+ (with built-in `tkinter`) is installed:

```bash
# Run the desktop application
py app.py
# (or: python app.py)

# Run all unit tests and GUI smoke test
py -m unittest discover -s tests -v
```
