"""Reports view: Full Academic Report, Merit List, and At-Risk Remedial List."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
from typing import Any

from analyzer import (
    analyze_class,
    export_students_csv,
    format_performance_report,
    get_available_classes,
)
from theme import font_tuple, get_mono_font_family
from ui.components import Card, RoundedButton


class ReportsView(tk.Frame):
    """Performance reports, ranked merit list, and export tools."""

    def __init__(self, parent: tk.Misc, app: Any) -> None:
        super().__init__(parent, bg=app.palette["app_bg"])
        self.app = app
        self._active_tab: str = "summary"
        self._class_var = tk.StringVar(value="All Classes")
        self._report_text: str = ""
        self._current_analysis: dict[str, Any] = {}
        self.refresh()

    def refresh(self, tab: str | None = None, **_kwargs: Any) -> None:
        """Render reports view for the chosen tab and class filter."""
        if tab in ("summary", "merit", "remedial"):
            self._active_tab = tab

        for child in self.winfo_children():
            child.destroy()

        p = self.app.palette
        config = self.app.config
        classes = ["All Classes", *get_available_classes(self.app.students)]
        if self._class_var.get() not in classes:
            self._class_var.set("All Classes")

        analysis = analyze_class(self.app.students, config, class_filter=self._class_var.get())
        self._current_analysis = analysis
        self._report_text = format_performance_report(
            analysis,
            config,
            title=f"Performance Report ({self._class_var.get()})",
        )

        outer = tk.Frame(self, bg=p["app_bg"])
        outer.pack(fill="both", expand=True, padx=24, pady=20)

        # Header
        hdr = tk.Frame(outer, bg=p["app_bg"])
        hdr.pack(fill="x", pady=(0, 14))

        t_col = tk.Frame(hdr, bg=p["app_bg"])
        t_col.pack(side="left", fill="x", expand=True)
        tk.Label(
            t_col,
            text="Performance Reports & Merit List",
            bg=p["app_bg"],
            fg=p["text_primary"],
            font=font_tuple(18, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            t_col,
            text="Generate class reports, view merit rankings, identify at-risk students, and export files",
            bg=p["app_bg"],
            fg=p["text_muted"],
            font=font_tuple(10),
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        actions = tk.Frame(hdr, bg=p["app_bg"])
        actions.pack(side="right", anchor="e")

        combo = ttk.Combobox(
            actions,
            textvariable=self._class_var,
            values=classes,
            state="readonly",
            width=15,
            style="App.TCombobox",
        )
        combo.pack(side="left", padx=(0, 8))
        combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        RoundedButton(
            actions,
            text="Copy Text",
            command=self._copy_report,
            bg_color=p["card_bg"],
            hover_color=p["card_border"],
            fg_color=p["text_primary"],
            outline_color=p["card_border"],
            parent_bg=p["app_bg"],
            height=34,
            width=96,
            font_size=9,
        ).pack(side="left", padx=(0, 8))

        RoundedButton(
            actions,
            text="Export CSV",
            command=self._export_csv,
            bg_color=p["accent_teal"],
            hover_color=p["accent_teal_hover"],
            parent_bg=p["app_bg"],
            height=34,
            width=102,
            font_size=9,
        ).pack(side="left", padx=(0, 8))

        RoundedButton(
            actions,
            text="Export .TXT",
            command=self._export_txt,
            bg_color=p["accent_blue"],
            hover_color=p["accent_blue_hover"],
            parent_bg=p["app_bg"],
            height=34,
            width=106,
            font_size=9,
        ).pack(side="left")

        # Tab Buttons
        tabs_bar = tk.Frame(outer, bg=p["app_bg"])
        tabs_bar.pack(fill="x", pady=(0, 12))

        tab_defs = [
            ("summary", "Full Performance Report"),
            ("merit", f"Merit List ({len(analysis['merit_list'])})"),
            ("remedial", f"Needs Improvement ({len(analysis['at_risk_students'])})"),
        ]
        for key, label in tab_defs:
            is_active = self._active_tab == key
            btn = RoundedButton(
                tabs_bar,
                text=label,
                command=lambda k=key: self.refresh(tab=k),
                bg_color=p["accent_blue"] if is_active else p["card_bg"],
                hover_color=p["accent_blue_hover"] if is_active else p["card_border"],
                fg_color="#FFFFFF" if is_active else p["text_primary"],
                outline_color="" if is_active else p["card_border"],
                parent_bg=p["app_bg"],
                height=34,
                width=max(145, len(label) * 8 + 26),
                font_size=9,
            )
            btn.pack(side="left", padx=(0, 8))

        # Body Card
        card = Card(outer, palette=p, padx=14, pady=14)
        card.pack(fill="both", expand=True)

        if self._active_tab == "summary":
            self._build_summary_tab(card.body, p)
        elif self._active_tab == "merit":
            self._build_merit_tab(card.body, analysis["merit_list"], p)
        else:
            self._build_remedial_tab(card.body, analysis["at_risk_students"], p)

    def _build_summary_tab(self, parent: tk.Frame, p: dict[str, str]) -> None:
        wrap = tk.Frame(parent, bg=p["card_bg"])
        wrap.pack(fill="both", expand=True)

        scroll = ttk.Scrollbar(wrap, orient="vertical", style="App.Vertical.TScrollbar")
        txt = tk.Text(
            wrap,
            wrap="none",
            width=60,
            height=20,
            bg=p["card_alt_bg"],
            fg=p["text_primary"],
            font=(get_mono_font_family(), 10),
            relief="flat",
            bd=0,
            padx=14,
            pady=12,
            yscrollcommand=scroll.set,
        )
        scroll.config(command=txt.yview)
        scroll.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)

        txt.insert("1.0", self._report_text)
        txt.configure(state="disabled")

    def _build_merit_tab(self, parent: tk.Frame, merit_list: list[dict[str, Any]], p: dict[str, str]) -> None:
        if not merit_list:
            tk.Label(
                parent,
                text="No passing students match the selected filter.",
                bg=p["card_bg"],
                fg=p["text_muted"],
                font=font_tuple(11),
            ).pack(pady=30)
            return

        cols = ("rank", "roll_no", "name", "class_name", "total", "percentage", "grade", "remark")
        scroll = ttk.Scrollbar(parent, orient="vertical", style="App.Vertical.TScrollbar")
        tree = ttk.Treeview(
            parent,
            columns=cols,
            show="headings",
            style="App.Treeview",
            yscrollcommand=scroll.set,
        )
        scroll.config(command=tree.yview)
        scroll.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)

        tree.tag_configure("odd", background=p["table_alt"])
        tree.tag_configure("even", background=p["card_bg"])

        col_specs = [
            ("rank", "Rank", 70, "center"),
            ("roll_no", "Roll No", 85, "center"),
            ("name", "Student Name", 190, "w"),
            ("class_name", "Class", 110, "center"),
            ("total", "Total Marks", 110, "center"),
            ("percentage", "Percentage", 100, "center"),
            ("grade", "Grade", 75, "center"),
            ("remark", "Remark", 210, "w"),
        ]
        for c, label, w, anchor in col_specs:
            tree.heading(c, text=label)
            tree.column(c, width=w, anchor=anchor)

        for idx, rec in enumerate(merit_list):
            tree.insert(
                "",
                "end",
                values=(
                    f"#{rec['rank']}",
                    rec["roll_no"],
                    rec["name"],
                    rec["class_name"],
                    f"{rec['total']:g} / {rec['max_total']:g}",
                    f"{rec['percentage']:.1f}%",
                    rec["grade"],
                    rec["remark"],
                ),
                tags=("odd" if idx % 2 else "even",),
            )

        tree.bind(
            "<Double-1>",
            lambda _e: self._open_tree_student(tree, 1),
        )

    def _build_remedial_tab(self, parent: tk.Frame, at_risk: list[dict[str, Any]], p: dict[str, str]) -> None:
        if not at_risk:
            tk.Label(
                parent,
                text="Great news! All students passed and scored 60% or above.",
                bg=p["card_bg"],
                fg=p["accent_green"],
                font=font_tuple(11, "bold"),
            ).pack(pady=30)
            return

        cols = ("roll_no", "name", "class_name", "percentage", "status", "weakest", "reason")
        scroll = ttk.Scrollbar(parent, orient="vertical", style="App.Vertical.TScrollbar")
        tree = ttk.Treeview(
            parent,
            columns=cols,
            show="headings",
            style="App.Treeview",
            yscrollcommand=scroll.set,
        )
        scroll.config(command=tree.yview)
        scroll.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)

        tree.tag_configure("odd", background=p["table_alt"])
        tree.tag_configure("even", background=p["card_bg"])
        tree.tag_configure("fail", foreground=p["accent_red"])

        col_specs = [
            ("roll_no", "Roll No", 80, "center"),
            ("name", "Student Name", 170, "w"),
            ("class_name", "Class", 105, "center"),
            ("percentage", "Overall %", 90, "center"),
            ("status", "Status", 75, "center"),
            ("weakest", "Weakest Subject", 160, "w"),
            ("reason", "Focus / Action Note", 260, "w"),
        ]
        for c, label, w, anchor in col_specs:
            tree.heading(c, text=label)
            tree.column(c, width=w, anchor=anchor)

        for idx, rec in enumerate(at_risk):
            w_sub = rec["weakest_subject"]
            weakest_txt = f"{w_sub[0]} ({w_sub[1]:g})" if w_sub else "—"
            tags = ["odd" if idx % 2 else "even"]
            if not rec["passed"]:
                tags.append("fail")
            tree.insert(
                "",
                "end",
                values=(
                    rec["roll_no"],
                    rec["name"],
                    rec["class_name"],
                    f"{rec['percentage']:.1f}%",
                    rec["status"],
                    weakest_txt,
                    rec["status_reason"],
                ),
                tags=tuple(tags),
            )

        tree.bind(
            "<Double-1>",
            lambda _e: self._open_tree_student(tree, 0),
        )

    def _open_tree_student(self, tree: ttk.Treeview, roll_idx: int) -> None:
        sel = tree.selection()
        if not sel:
            return
        values = tree.item(sel[0], "values")
        if values and len(values) > roll_idx:
            self.app.navigate("analyze", roll_no=str(values[roll_idx]))

    def _copy_report(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self._report_text)
        self.app.show_toast("Report copied to clipboard!", "success")

    def _export_txt(self) -> None:
        file_path = filedialog.asksaveasfilename(
            title="Save Performance Report",
            defaultextension=".txt",
            initialfile="gradewise_report.txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not file_path:
            return
        Path(file_path).write_text(self._report_text, encoding="utf-8")
        self.app.show_toast("Report saved as .txt!", "success")

    def _export_csv(self) -> None:
        rows = self._current_analysis.get("ranked", [])
        if not rows:
            self.app.show_toast("No records to export.", "warning")
            return
        file_path = filedialog.asksaveasfilename(
            title="Export Ranked Results to CSV",
            defaultextension=".csv",
            initialfile="gradewise_ranked_results.csv",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )
        if not file_path:
            return
        export_students_csv(Path(file_path), rows, self.app.config["subjects"])
        self.app.show_toast("Ranked results exported to CSV!", "success")
