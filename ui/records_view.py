"""Student Records view with search, filters, sortable Treeview, and CSV I/O."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any

from analyzer import (
    analyze_class,
    export_students_csv,
    get_available_classes,
    import_students_csv,
)
from theme import font_tuple
from ui.components import Card, RoundedButton


class StudentRecordsView(tk.Frame):
    """Manage, search, filter, import, export, edit, and delete student records."""

    def __init__(self, parent: tk.Misc, app: Any) -> None:
        super().__init__(parent, bg=app.palette["app_bg"])
        self.app = app
        self._search_var = tk.StringVar()
        self._class_var = tk.StringVar(value="All Classes")
        self._status_var = tk.StringVar(value="All Status")
        self._grade_var = tk.StringVar(value="All Grades")
        self._sort_col: str = "roll_no"
        self._sort_desc: bool = False
        self._tree: ttk.Treeview | None = None
        self._count_lbl: tk.Label | None = None
        self._current_rows: list[dict[str, Any]] = []

        self._search_var.trace_add("write", lambda *_args: self._populate_table())
        self.refresh()

    def refresh(self, **_kwargs: Any) -> None:
        """Rebuild toolbar and Treeview table."""
        self._tree = None
        self._count_lbl = None
        for child in self.winfo_children():
            child.destroy()

        p = self.app.palette
        config = self.app.config

        outer = tk.Frame(self, bg=p["app_bg"])
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        # Header
        hdr = tk.Frame(outer, bg=p["app_bg"])
        hdr.pack(fill="x", pady=(0, 14))

        t_col = tk.Frame(hdr, bg=p["app_bg"])
        t_col.pack(side="left", fill="x", expand=True)
        tk.Label(
            t_col,
            text="Student Records",
            bg=p["app_bg"],
            fg=p["text_primary"],
            font=font_tuple(18, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            t_col,
            text="Search, sort, edit, or import/export student marks. Double-click any row to inspect its report card.",
            bg=p["app_bg"],
            fg=p["text_muted"],
            font=font_tuple(10),
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        hdr_btns = tk.Frame(hdr, bg=p["app_bg"])
        hdr_btns.pack(side="right", anchor="e")

        RoundedButton(
            hdr_btns,
            text="Import CSV",
            command=self._import_csv,
            bg_color=p["card_bg"],
            hover_color=p["card_border"],
            fg_color=p["text_primary"],
            outline_color=p["card_border"],
            parent_bg=p["app_bg"],
            height=34,
            width=105,
            font_size=9,
        ).pack(side="left", padx=(0, 8))

        RoundedButton(
            hdr_btns,
            text="Export CSV",
            command=self._export_csv,
            bg_color=p["accent_teal"],
            hover_color=p["accent_teal_hover"],
            parent_bg=p["app_bg"],
            height=34,
            width=105,
            font_size=9,
        ).pack(side="left", padx=(0, 8))

        RoundedButton(
            hdr_btns,
            text="+ Add Student",
            command=lambda: self.app.navigate("add_student"),
            bg_color=p["accent_blue"],
            hover_color=p["accent_blue_hover"],
            parent_bg=p["app_bg"],
            height=34,
            width=125,
            font_size=9,
        ).pack(side="left")

        # Filter & Actions Card
        filter_card = Card(outer, palette=p, padx=14, pady=12)
        filter_card.pack(fill="x", pady=(0, 12))

        f_row = tk.Frame(filter_card.body, bg=p["card_bg"])
        f_row.pack(fill="x")

        tk.Label(
            f_row,
            text="Search:",
            bg=p["card_bg"],
            fg=p["text_secondary"],
            font=font_tuple(9, "bold"),
        ).pack(side="left", padx=(0, 6))

        search_entry = tk.Entry(
            f_row,
            textvariable=self._search_var,
            bg=p["input_bg"],
            fg=p["text_primary"],
            insertbackground=p["text_primary"],
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=p["input_border"],
            highlightcolor=p["accent_blue"],
            font=font_tuple(10),
            width=24,
        )
        search_entry.pack(side="left", ipady=4, padx=(0, 12))

        classes = ["All Classes", *get_available_classes(self.app.students)]
        if self._class_var.get() not in classes:
            self._class_var.set("All Classes")

        for var, vals, width in [
            (self._class_var, classes, 14),
            (self._status_var, ["All Status", "Pass", "Fail"], 12),
            (self._grade_var, ["All Grades", *(g["grade"] for g in config["grade_scale"])], 12),
        ]:
            cb = ttk.Combobox(
                f_row,
                textvariable=var,
                values=vals,
                state="readonly",
                width=width,
                style="App.TCombobox",
            )
            cb.pack(side="left", padx=(0, 8))
            cb.bind("<<ComboboxSelected>>", lambda _e: self._populate_table())

        self._count_lbl = tk.Label(
            f_row,
            text="",
            bg=p["card_bg"],
            fg=p["text_muted"],
            font=font_tuple(9, "bold"),
        )
        self._count_lbl.pack(side="right")

        # Table Card
        table_card = Card(outer, palette=p, padx=12, pady=12)
        table_card.pack(fill="both", expand=True)

        subjects: list[str] = config["subjects"]
        columns = ["roll_no", "name", "class_name", *subjects, "total", "percentage", "grade", "status"]

        tree_wrap = tk.Frame(table_card.body, bg=p["card_bg"])
        tree_wrap.pack(fill="both", expand=True)

        y_scroll = ttk.Scrollbar(tree_wrap, orient="vertical", style="App.Vertical.TScrollbar")
        x_scroll = ttk.Scrollbar(tree_wrap, orient="horizontal")

        self._tree = ttk.Treeview(
            tree_wrap,
            columns=columns,
            show="headings",
            style="App.Treeview",
            selectmode="extended",
            yscrollcommand=y_scroll.set,
            xscrollcommand=x_scroll.set,
        )
        y_scroll.config(command=self._tree.yview)
        x_scroll.config(command=self._tree.xview)

        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")
        self._tree.pack(side="left", fill="both", expand=True)

        self._tree.tag_configure("odd", background=p["table_alt"])
        self._tree.tag_configure("even", background=p["card_bg"])
        self._tree.tag_configure("fail_row", foreground=p["accent_red"])

        headings = {
            "roll_no": ("Roll", 64, "center"),
            "name": ("Student Name", 142, "w"),
            "class_name": ("Class", 88, "center"),
            "total": ("Total", 76, "center"),
            "percentage": ("Avg %", 68, "center"),
            "grade": ("Grade", 58, "center"),
            "status": ("Status", 64, "center"),
        }
        for col in columns:
            if col in headings:
                label, width, anchor = headings[col]
            else:
                label, width, anchor = col, max(76, min(116, len(col) * 7 + 14)), "center"
            self._tree.heading(col, text=label, command=lambda c=col: self._sort_by(c))
            self._tree.column(col, width=width, minwidth=54, anchor=anchor)

        self._tree.bind("<Double-1>", lambda _e: self._view_selected())

        # Bottom Action Row
        act_row = tk.Frame(table_card.body, bg=p["card_bg"])
        act_row.pack(fill="x", pady=(10, 0))

        RoundedButton(
            act_row,
            text="View Report Card",
            command=self._view_selected,
            bg_color=p["accent_purple"],
            hover_color=p["accent_purple_hover"],
            parent_bg=p["card_bg"],
            height=34,
            width=145,
            font_size=9,
        ).pack(side="left", padx=(0, 8))

        RoundedButton(
            act_row,
            text="Edit Selected",
            command=self._edit_selected,
            bg_color=p["accent_blue"],
            hover_color=p["accent_blue_hover"],
            parent_bg=p["card_bg"],
            height=34,
            width=125,
            font_size=9,
        ).pack(side="left", padx=(0, 8))

        RoundedButton(
            act_row,
            text="Delete Selected",
            command=self._delete_selected,
            bg_color=p["accent_red"],
            hover_color=p["accent_red_hover"],
            parent_bg=p["card_bg"],
            height=34,
            width=130,
            font_size=9,
        ).pack(side="right")

        self._populate_table()

    def _sort_by(self, col: str) -> None:
        if self._sort_col == col:
            self._sort_desc = not self._sort_desc
        else:
            self._sort_col = col
            self._sort_desc = False
        self._populate_table()

    def _populate_table(self) -> None:
        if not self.winfo_exists() or self._tree is None or not self._tree.winfo_exists():
            return
        for row_id in self._tree.get_children():
            self._tree.delete(row_id)

        config = self.app.config
        subjects: list[str] = config["subjects"]
        analysis = analyze_class(self.app.students, config)
        rows = analysis["evaluated"]

        query = self._search_var.get().strip().lower()
        cls_filter = self._class_var.get()
        status_filter = self._status_var.get()
        grade_filter = self._grade_var.get()

        filtered: list[dict[str, Any]] = []
        for rec in rows:
            if cls_filter != "All Classes" and rec["class_name"] != cls_filter:
                continue
            if status_filter != "All Status" and rec["status"] != status_filter:
                continue
            if grade_filter != "All Grades" and rec["grade"] != grade_filter:
                continue
            if query:
                haystack = f"{rec['roll_no']} {rec['name']} {rec['class_name']}".lower()
                if query not in haystack:
                    continue
            filtered.append(rec)

        def sort_key(item: dict[str, Any]) -> Any:
            col = self._sort_col
            if col in subjects:
                return item["marks"].get(col, 0.0)
            if col == "roll_no":
                try:
                    return (0, int(item["roll_no"]))
                except ValueError:
                    return (1, item["roll_no"].lower())
            val = item.get(col, "")
            return val.lower() if isinstance(val, str) else val

        filtered.sort(key=sort_key, reverse=self._sort_desc)
        self._current_rows = filtered

        for idx, rec in enumerate(filtered):
            values = [
                rec["roll_no"],
                rec["name"],
                rec["class_name"],
                *[f"{rec['marks'].get(s, 0.0):g}" for s in subjects],
                f"{rec['total']:g}/{rec['max_total']:g}",
                f"{rec['percentage']:.1f}%",
                rec["grade"],
                rec["status"],
            ]
            tags = ["odd" if idx % 2 else "even"]
            if not rec["passed"]:
                tags.append("fail_row")
            self._tree.insert("", "end", iid=rec["roll_no"], values=values, tags=tuple(tags))

        if self._count_lbl:
            self._count_lbl.configure(text=f"Showing {len(filtered)} of {len(rows)} students")

    def _get_selected_rolls(self) -> list[str]:
        if self._tree is None:
            return []
        return list(self._tree.selection())

    def _view_selected(self) -> None:
        rolls = self._get_selected_rolls()
        if not rolls:
            self.app.show_toast("Select a student row first.", "warning")
            return
        self.app.navigate("analyze", roll_no=rolls[0])

    def _edit_selected(self) -> None:
        rolls = self._get_selected_rolls()
        if not rolls:
            self.app.show_toast("Select a student row to edit.", "warning")
            return
        self.app.navigate("add_student", roll_no=rolls[0])

    def _delete_selected(self) -> None:
        rolls = self._get_selected_rolls()
        if not rolls:
            self.app.show_toast("Select one or more rows to delete.", "warning")
            return
        confirm = messagebox.askyesno(
            "Delete Student Records",
            f"Are you sure you want to delete {len(rolls)} selected student record(s)?",
        )
        if confirm:
            self.app.delete_students(rolls)
            self.refresh()

    def _export_csv(self) -> None:
        if not self._current_rows:
            self.app.show_toast("No records to export.", "warning")
            return
        file_path = filedialog.asksaveasfilename(
            title="Export Student Records to CSV",
            defaultextension=".csv",
            initialfile="gradewise_students.csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if not file_path:
            return
        export_students_csv(Path(file_path), self._current_rows, self.app.config["subjects"])
        self.app.show_toast(f"Exported {len(self._current_rows)} records to CSV.", "success")

    def _import_csv(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Import Student Records from CSV",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if not file_path:
            return
        imported, warnings = import_students_csv(
            Path(file_path),
            self.app.config["subjects"],
            float(self.app.config["max_marks_per_subject"]),
        )
        if not imported:
            msg = "\n".join(warnings[:5]) if warnings else "No valid student rows found."
            messagebox.showwarning("Import CSV", msg)
            return

        added, updated = self.app.import_students(imported)
        self.refresh()
        summary = f"Imported {added} new and updated {updated} existing student(s)."
        if warnings:
            messagebox.showinfo("Import Completed with Notes", summary + "\n\n" + "\n".join(warnings[:5]))
        else:
            self.app.show_toast(summary, "success")
