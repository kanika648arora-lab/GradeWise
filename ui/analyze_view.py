"""Analyze Results view: individual student report card & subject vs class chart."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any

from analyzer import analyze_class
from theme import font_tuple
from ui.components import BarChartCanvas, Card, RoundedButton, ScrollableFrame, StatCard


class AnalyzeResultsView(tk.Frame):
    """Detailed individual student performance report card and comparison view."""

    def __init__(self, parent: tk.Misc, app: Any) -> None:
        super().__init__(parent, bg=app.palette["app_bg"])
        self.app = app
        self._selected_label_var = tk.StringVar()
        self._label_to_roll: dict[str, str] = {}

        self._scroll = ScrollableFrame(self, bg=app.palette["app_bg"])
        self._scroll.pack(fill="both", expand=True)
        self._body = self._scroll.content
        self.refresh()

    def refresh(self, roll_no: str | None = None, **_kwargs: Any) -> None:
        """Render detailed report card for the selected student."""
        for child in self._body.winfo_children():
            child.destroy()

        p = self.app.palette
        config = self.app.config
        analysis = analyze_class(self.app.students, config)
        evaluated = analysis["ranked"]

        container = tk.Frame(self._body, bg=p["app_bg"])
        container.pack(fill="both", expand=True, padx=24, pady=20)

        # Header & Student Picker
        hdr = tk.Frame(container, bg=p["app_bg"])
        hdr.pack(fill="x", pady=(0, 16))

        title_col = tk.Frame(hdr, bg=p["app_bg"])
        title_col.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_col,
            text="Analyze Student Results",
            bg=p["app_bg"],
            fg=p["text_primary"],
            font=font_tuple(18, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            title_col,
            text="Inspect individual scorecards, class standing, and subject-level focus areas",
            bg=p["app_bg"],
            fg=p["text_muted"],
            font=font_tuple(10),
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        if not evaluated:
            empty_card = Card(
                container,
                palette=p,
                title="No Students Available",
                subtitle="Add at least one student to analyze marks and view report cards.",
            )
            empty_card.pack(fill="x")
            RoundedButton(
                empty_card.body,
                text="+ Add First Student",
                command=lambda: self.app.navigate("add_student"),
                bg_color=p["accent_blue"],
                hover_color=p["accent_blue_hover"],
                parent_bg=p["card_bg"],
                height=38,
                width=165,
            ).pack(anchor="w", pady=8)
            return

        self._label_to_roll = {}
        choices: list[str] = []
        target_label: str | None = None
        for rec in evaluated:
            lbl = f"{rec['roll_no']}  —  {rec['name']} ({rec['class_name']})"
            choices.append(lbl)
            self._label_to_roll[lbl] = rec["roll_no"]
            if roll_no is not None and str(rec["roll_no"]) == str(roll_no):
                target_label = lbl

        if target_label is not None:
            self._selected_label_var.set(target_label)
        elif self._selected_label_var.get() not in self._label_to_roll:
            self._selected_label_var.set(choices[0])

        active_roll = self._label_to_roll[self._selected_label_var.get()]
        student = next(rec for rec in evaluated if rec["roll_no"] == active_roll)

        picker_box = tk.Frame(hdr, bg=p["app_bg"])
        picker_box.pack(side="right", anchor="e")

        combo = ttk.Combobox(
            picker_box,
            textvariable=self._selected_label_var,
            values=choices,
            state="readonly",
            width=34,
            style="App.TCombobox",
        )
        combo.pack(side="left", padx=(0, 10))
        combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        RoundedButton(
            picker_box,
            text="Edit Marks",
            command=lambda: self.app.navigate("add_student", roll_no=student["roll_no"]),
            bg_color=p["accent_blue"],
            hover_color=p["accent_blue_hover"],
            parent_bg=p["app_bg"],
            height=34,
            width=110,
            font_size=9,
        ).pack(side="left")

        # Status Banner
        banner_bg = p["accent_green_soft"] if student["passed"] else p["accent_red_soft"]
        banner_fg = p["accent_green"] if student["passed"] else p["accent_red"]

        banner = tk.Frame(container, bg=banner_bg, highlightbackground=banner_fg, highlightthickness=1)
        banner.pack(fill="x", pady=(0, 16))
        b_inner = tk.Frame(banner, bg=banner_bg)
        b_inner.pack(fill="x", padx=16, pady=12)

        tk.Label(
            b_inner,
            text=f"{student['name']}  •  Roll #{student['roll_no']}  •  {student['class_name']}",
            bg=banner_bg,
            fg=p["text_primary"],
            font=font_tuple(13, "bold"),
        ).pack(side="left")

        tk.Label(
            b_inner,
            text=f"  {student['status'].upper()}  |  {student['status_reason']}  ",
            bg=banner_fg,
            fg="#FFFFFF",
            font=font_tuple(9, "bold"),
            padx=10,
            pady=4,
        ).pack(side="right")

        # 4 KPI Cards for Selected Student
        kpi_grid = tk.Frame(container, bg=p["app_bg"])
        kpi_grid.pack(fill="x", pady=(0, 16))
        for c in range(4):
            kpi_grid.grid_columnconfigure(c, weight=1, uniform="stu_kpi")

        rank_val = f"#{student['rank']}" if student["rank"] else "N/A"
        rank_sub = (
            f"Out of {analysis['passed_count']} passing students"
            if student["rank"]
            else "Excluded from merit rank (Fail)"
        )

        kpis = [
            (
                "Total Marks",
                f"{student['total']:g} / {student['max_total']:g}",
                f"Average {student['average']:.1f} per subject",
                p["accent_blue"],
                p["accent_blue_soft"],
                "average",
            ),
            (
                "Percentage Score",
                f"{student['percentage']:.1f}%",
                f"Class avg: {analysis['class_average_pct']:.1f}%",
                p["accent_purple"],
                p["accent_purple_soft"],
                "students",
            ),
            (
                "Assigned Grade",
                student["grade"],
                student["remark"],
                p["accent_green"] if student["passed"] else p["accent_red"],
                p["accent_green_soft"] if student["passed"] else p["accent_red_soft"],
                "pass" if student["passed"] else "alert",
            ),
            (
                "Merit Standing",
                rank_val,
                rank_sub,
                p["accent_amber"],
                p["accent_amber_soft"],
                "trophy",
            ),
        ]

        for col, (t, v, s, ac, sb, ik) in enumerate(kpis):
            StatCard(
                kpi_grid,
                palette=p,
                title=t,
                value=v,
                subtitle=s,
                accent_color=ac,
                soft_bg=sb,
                icon_kind=ik,
            ).grid(row=0, column=col, sticky="nsew", padx=(0, 0 if col == 3 else 12))

        # Chart + Breakdown row
        split = tk.Frame(container, bg=p["app_bg"])
        split.pack(fill="both", expand=True)
        split.grid_columnconfigure(0, weight=3, uniform="ana")
        split.grid_columnconfigure(1, weight=2, uniform="ana")

        chart_card = Card(
            split,
            palette=p,
            title="Subject Score vs Class Average",
            subtitle=f"Colored bar: {student['name']}  |  Gray bar: Class Average  |  Dashed line: Pass Mark ({config['pass_mark_per_subject']:g})",
        )
        chart_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        chart = BarChartCanvas(chart_card.body, palette=p, height=280)
        chart.pack(fill="both", expand=True)

        max_mark = float(config["max_marks_per_subject"])
        pass_mark = float(config["pass_mark_per_subject"])
        chart_items = []
        for subj, mark in student["marks"].items():
            cls_avg = analysis["subject_stats"][subj]["avg_mark"]
            chart_items.append(
                {
                    "label": subj,
                    "value": mark,
                    "color": p["accent_red"] if mark < pass_mark else p["accent_blue"],
                    "compare_value": cls_avg,
                    "compare_color": p["text_muted"],
                }
            )
        chart.set_data(
            chart_items,
            max_y=max_mark,
            threshold_y=pass_mark,
            threshold_label=f"Pass ({pass_mark:g})",
        )

        # Right card: Breakdown & Focus Notes
        detail_card = Card(
            split,
            palette=p,
            title="Subject Breakdown",
            subtitle="Comparison against class mean and passing threshold",
        )
        detail_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        for subj, mark in student["marks"].items():
            cls_avg = analysis["subject_stats"][subj]["avg_mark"]
            diff = round(mark - cls_avg, 1)
            diff_str = f"+{diff:g}" if diff >= 0 else f"{diff:g}"
            is_pass = mark >= pass_mark

            row = tk.Frame(
                detail_card.body,
                bg=p["card_alt_bg"],
                highlightbackground=p["card_border"],
                highlightthickness=1,
            )
            row.pack(fill="x", pady=(0, 7))
            r_in = tk.Frame(row, bg=p["card_alt_bg"])
            r_in.pack(fill="x", padx=10, pady=7)

            left_box = tk.Frame(r_in, bg=p["card_alt_bg"])
            left_box.pack(side="left", fill="x", expand=True)
            tk.Label(
                left_box,
                text=subj,
                bg=p["card_alt_bg"],
                fg=p["text_primary"],
                font=font_tuple(10, "bold"),
                anchor="w",
            ).pack(anchor="w")
            tk.Label(
                left_box,
                text=f"Class Avg: {cls_avg:.1f}  ({diff_str} vs class)",
                bg=p["card_alt_bg"],
                fg=p["text_muted"],
                font=font_tuple(8),
                anchor="w",
            ).pack(anchor="w")

            tk.Label(
                r_in,
                text=f"{mark:g} / {max_mark:g}",
                bg=p["card_alt_bg"],
                fg=p["text_primary"],
                font=font_tuple(10, "bold"),
            ).pack(side="left", padx=(0, 8))

            tk.Label(
                r_in,
                text="PASS" if is_pass else "FAIL",
                bg=p["accent_green_soft"] if is_pass else p["accent_red_soft"],
                fg=p["accent_green"] if is_pass else p["accent_red"],
                font=font_tuple(8, "bold"),
                padx=7,
                pady=2,
            ).pack(side="right")

        if student["strongest_subject"] and student["weakest_subject"]:
            s_name, s_val = student["strongest_subject"]
            w_name, w_val = student["weakest_subject"]
            tk.Frame(detail_card.body, bg=p["card_border"], height=1).pack(fill="x", pady=(6, 8))
            tk.Label(
                detail_card.body,
                text=f"Strength: {s_name} ({s_val:g})   •   Focus Needed: {w_name} ({w_val:g})",
                bg=p["card_bg"],
                fg=p["text_secondary"],
                font=font_tuple(9, "bold"),
                wraplength=360,
                justify="left",
                anchor="w",
            ).pack(fill="x")
