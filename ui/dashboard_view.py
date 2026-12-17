"""Dashboard view combining KPIs, quick actions, focus areas, and charts."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
from typing import Any

from analyzer import analyze_class, format_performance_report, get_available_classes
from theme import font_tuple
from ui.components import (
    BarChartCanvas,
    Card,
    ProgressBarCanvas,
    RoundedButton,
    ScrollableFrame,
    StatCard,
)


class DashboardView(tk.Frame):
    """Overview dashboard displaying class metrics, quick actions, and charts."""

    def __init__(self, parent: tk.Misc, app: Any) -> None:
        super().__init__(parent, bg=app.palette["app_bg"])
        self.app = app
        self._class_filter_var = tk.StringVar(value="All Classes")
        self._scroll = ScrollableFrame(self, bg=app.palette["app_bg"])
        self._scroll.pack(fill="both", expand=True)
        self._body = self._scroll.content
        self.refresh()

    def refresh(self, **_kwargs: Any) -> None:
        """Rebuild dashboard widgets from current student and configuration state."""
        for child in self._body.winfo_children():
            child.destroy()

        p = self.app.palette
        students = self.app.students
        config = self.app.config

        classes = get_available_classes(students)
        filter_choices = ["All Classes", *classes]
        if self._class_filter_var.get() not in filter_choices:
            self._class_filter_var.set("All Classes")

        active_filter = self._class_filter_var.get()
        analysis = analyze_class(students, config, class_filter=active_filter)

        container = tk.Frame(self._body, bg=p["app_bg"])
        container.pack(fill="both", expand=True, padx=24, pady=20)

        # Header row
        header = tk.Frame(container, bg=p["app_bg"])
        header.pack(fill="x", pady=(0, 16))

        title_box = tk.Frame(header, bg=p["app_bg"])
        title_box.pack(side="left", fill="x", expand=True)

        tk.Label(
            title_box,
            text="Welcome Back!",
            bg=p["app_bg"],
            fg=p["text_primary"],
            font=font_tuple(20, "bold"),
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            title_box,
            text=f"Academic Performance Overview  •  {config['school_name']} ({config['academic_year']})",
            bg=p["app_bg"],
            fg=p["text_muted"],
            font=font_tuple(10),
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        controls = tk.Frame(header, bg=p["app_bg"])
        controls.pack(side="right", anchor="e")

        tk.Label(
            controls,
            text="Class Filter:",
            bg=p["app_bg"],
            fg=p["text_secondary"],
            font=font_tuple(9, "bold"),
        ).pack(side="left", padx=(0, 6))

        class_combo = ttk.Combobox(
            controls,
            textvariable=self._class_filter_var,
            values=filter_choices,
            state="readonly",
            width=15,
            style="App.TCombobox",
        )
        class_combo.pack(side="left", padx=(0, 10))
        class_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        RoundedButton(
            controls,
            text="Export Report",
            command=lambda: self._quick_export_report(analysis),
            bg_color=p["accent_blue"],
            hover_color=p["accent_blue_hover"],
            parent_bg=p["app_bg"],
            height=34,
            width=124,
            font_size=9,
        ).pack(side="left")

        # KPI Cards Row
        kpi_grid = tk.Frame(container, bg=p["app_bg"])
        kpi_grid.pack(fill="x", pady=(0, 16))
        for col in range(4):
            kpi_grid.grid_columnconfigure(col, weight=1, uniform="kpi")

        max_total = len(config["subjects"]) * float(config["max_marks_per_subject"])
        top = analysis["highest_student"]
        top_pct = f"{top['percentage']:.1f}%" if top else "—"
        top_sub = f"{top['name']} (Grade {top['grade']})" if top else "No student data"

        kpi_specs = [
            (
                "Total Students",
                str(analysis["total_students"]),
                f"{len(analysis['class_stats'])} active class(es)",
                p["accent_blue"],
                p["accent_blue_soft"],
                "students",
            ),
            (
                "Class Average",
                f"{analysis['class_average_pct']:.1f}%",
                f"Avg {analysis['class_average_total']:.1f} / {max_total:g} marks",
                p["accent_purple"],
                p["accent_purple_soft"],
                "average",
            ),
            (
                "Pass Percentage",
                f"{analysis['pass_rate']:.1f}%",
                f"{analysis['passed_count']} Passed  •  {analysis['failed_count']} Failed",
                p["accent_green"],
                p["accent_green_soft"],
                "pass",
            ),
            (
                "Highest Score",
                top_pct,
                top_sub,
                p["accent_amber"],
                p["accent_amber_soft"],
                "trophy",
            ),
        ]

        for col, (title, val, sub, accent, soft_bg, icon_kind) in enumerate(kpi_specs):
            pad_r = 0 if col == 3 else 12
            card = StatCard(
                kpi_grid,
                palette=p,
                title=title,
                value=val,
                subtitle=sub,
                accent_color=accent,
                soft_bg=soft_bg,
                icon_kind=icon_kind,
            )
            card.grid(row=0, column=col, sticky="nsew", padx=(0, pad_r))

        # Middle Row: Quick Actions + System Info (Left) | Focus Areas + Merit Preview (Right)
        mid_grid = tk.Frame(container, bg=p["app_bg"])
        mid_grid.pack(fill="x", pady=(0, 16))
        mid_grid.grid_columnconfigure(0, weight=1, uniform="mid")
        mid_grid.grid_columnconfigure(1, weight=1, uniform="mid")

        left_card = Card(
            mid_grid,
            palette=p,
            title="Quick Actions & System Info",
            subtitle="Jump directly to common workflows",
        )
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        actions = [
            ("+ Enter New Student & Marks", p["accent_blue"], p["accent_blue_hover"], lambda: self.app.navigate("add_student")),
            ("Analyze Student Results", p["accent_purple"], p["accent_purple_hover"], lambda: self.app.navigate("analyze")),
            ("Generate Merit List", p["accent_pink"], p["accent_pink_hover"], lambda: self.app.navigate("reports", tab="merit")),
            ("Manage Student Records", p["accent_teal"], p["accent_teal_hover"], lambda: self.app.navigate("records")),
        ]
        for label, bg_c, hov_c, cmd in actions:
            btn = RoundedButton(
                left_card.body,
                text=label,
                command=cmd,
                bg_color=bg_c,
                hover_color=hov_c,
                parent_bg=p["card_bg"],
                height=38,
                radius=10,
                font_size=10,
            )
            btn.pack(fill="x", pady=(0, 8))

        tk.Frame(left_card.body, bg=p["card_border"], height=1).pack(fill="x", pady=(6, 10))

        sys_rows = [
            ("Institution", config["school_name"]),
            ("Academic Year / Term", f"{config['academic_year']}  ({config['semester']})"),
            ("Passing Threshold", f"{config['pass_mark_per_subject']:g}/{config['max_marks_per_subject']:g} per subject  |  {config['min_overall_percentage']:g}% overall"),
            ("Active Subjects", f"{len(config['subjects'])} subjects ({max_total:g} max marks)"),
            ("Last Updated", config.get("last_updated", "Just now")),
        ]
        for k, v in sys_rows:
            row = tk.Frame(left_card.body, bg=p["card_bg"])
            row.pack(fill="x", pady=2)
            tk.Label(
                row,
                text=f"{k}:",
                bg=p["card_bg"],
                fg=p["text_muted"],
                font=font_tuple(9),
                anchor="w",
            ).pack(side="left")
            tk.Label(
                row,
                text=v,
                bg=p["card_bg"],
                fg=p["text_primary"],
                font=font_tuple(9, "bold"),
                anchor="e",
            ).pack(side="right")

        # Right column: Focus Areas + Top Merit Students
        right_col = tk.Frame(mid_grid, bg=p["app_bg"])
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        focus_card = Card(
            right_col,
            palette=p,
            title="Focus Areas (Needs Improvement)",
            subtitle="Lowest-scoring subjects & students requiring support",
            bg_override=p["alert_bg"],
            border_override=p["alert_border"],
        )
        focus_card.pack(fill="x", pady=(0, 12))

        weak_subjects = analysis["focus_subjects"][:3]
        if weak_subjects:
            for item in weak_subjects:
                s_row = tk.Frame(focus_card.body, bg=p["alert_bg"])
                s_row.pack(fill="x", pady=(0, 8))

                top_line = tk.Frame(s_row, bg=p["alert_bg"])
                top_line.pack(fill="x")
                tk.Label(
                    top_line,
                    text=item["subject"],
                    bg=p["alert_bg"],
                    fg=p["text_primary"],
                    font=font_tuple(9, "bold"),
                ).pack(side="left")
                tk.Label(
                    top_line,
                    text=f"Avg {item['avg_pct']:.1f}%  •  Pass {item['pass_rate']:.0f}%",
                    bg=p["alert_bg"],
                    fg=p["accent_red"],
                    font=font_tuple(9, "bold"),
                ).pack(side="right")

                ProgressBarCanvas(
                    s_row,
                    percentage=item["avg_pct"],
                    fill_color=p["accent_red"],
                    track_color=p["alert_border"],
                    parent_bg=p["alert_bg"],
                    height=8,
                ).pack(fill="x", pady=(4, 0))
        else:
            tk.Label(
                focus_card.body,
                text="Add student records to detect subject focus areas.",
                bg=p["alert_bg"],
                fg=p["text_muted"],
                font=font_tuple(9),
            ).pack(anchor="w")

        at_risk = analysis["at_risk_students"]
        if at_risk:
            names_preview = ", ".join(f"{s['name']} ({s['percentage']:.0f}%)" for s in at_risk[:3])
            extra = f" +{len(at_risk) - 3} more" if len(at_risk) > 3 else ""
            tk.Label(
                focus_card.body,
                text=f"Attention Needed ({len(at_risk)}): {names_preview}{extra}",
                bg=p["alert_bg"],
                fg=p["accent_red"],
                font=font_tuple(9, "bold"),
                wraplength=420,
                justify="left",
                anchor="w",
            ).pack(fill="x", pady=(4, 0))

        merit_card = Card(
            right_col,
            palette=p,
            title="Top Performers (Merit Preview)",
            subtitle="Leading students ranked by percentage",
        )
        merit_card.pack(fill="both", expand=True)

        top_three = analysis["merit_list"][:3]
        if top_three:
            badge_colors = [p["accent_amber"], p["accent_blue"], p["accent_purple"]]
            for idx, rec in enumerate(top_three):
                m_row = tk.Frame(merit_card.body, bg=p["card_alt_bg"], highlightbackground=p["card_border"], highlightthickness=1)
                m_row.pack(fill="x", pady=(0, 7))
                inner_m = tk.Frame(m_row, bg=p["card_alt_bg"])
                inner_m.pack(fill="x", padx=10, pady=7)

                tk.Label(
                    inner_m,
                    text=f"#{rec['rank']}",
                    bg=badge_colors[idx % len(badge_colors)],
                    fg="#FFFFFF",
                    font=font_tuple(9, "bold"),
                    padx=7,
                    pady=2,
                ).pack(side="left", padx=(0, 10))

                info = tk.Frame(inner_m, bg=p["card_alt_bg"])
                info.pack(side="left", fill="x", expand=True)
                tk.Label(
                    info,
                    text=f"{rec['name']}  ({rec['roll_no']})",
                    bg=p["card_alt_bg"],
                    fg=p["text_primary"],
                    font=font_tuple(10, "bold"),
                    anchor="w",
                ).pack(anchor="w")
                tk.Label(
                    info,
                    text=f"{rec['class_name']}  •  {rec['total']:g}/{rec['max_total']:g}",
                    bg=p["card_alt_bg"],
                    fg=p["text_muted"],
                    font=font_tuple(8),
                    anchor="w",
                ).pack(anchor="w")

                tk.Label(
                    inner_m,
                    text=f"{rec['percentage']:.1f}% ({rec['grade']})",
                    bg=p["card_alt_bg"],
                    fg=p["accent_green"],
                    font=font_tuple(10, "bold"),
                ).pack(side="right")
        else:
            tk.Label(
                merit_card.body,
                text="No passing students available yet.",
                bg=p["card_bg"],
                fg=p["text_muted"],
                font=font_tuple(9),
            ).pack(anchor="w", pady=8)

        # Bottom Row: Subject-wise Performance Bars | Grade Distribution & Class Performance
        bot_grid = tk.Frame(container, bg=p["app_bg"])
        bot_grid.pack(fill="x", pady=(0, 10))
        bot_grid.grid_columnconfigure(0, weight=1, uniform="bot")
        bot_grid.grid_columnconfigure(1, weight=1, uniform="bot")

        subj_card = Card(
            bot_grid,
            palette=p,
            title="Subject-wise Performance",
            subtitle="Average marks percentage and pass rate per subject",
        )
        subj_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        subj_colors = [
            p["accent_blue"],
            p["accent_teal"],
            p["accent_amber"],
            p["accent_purple"],
            p["accent_pink"],
        ]
        for idx, (subj, stats) in enumerate(analysis["subject_stats"].items()):
            color = subj_colors[idx % len(subj_colors)]
            s_block = tk.Frame(subj_card.body, bg=p["card_bg"])
            s_block.pack(fill="x", pady=(0, 11))

            hdr = tk.Frame(s_block, bg=p["card_bg"])
            hdr.pack(fill="x")
            tk.Label(
                hdr,
                text=subj,
                bg=p["card_bg"],
                fg=p["text_primary"],
                font=font_tuple(10, "bold"),
            ).pack(side="left")
            tk.Label(
                hdr,
                text=f"{stats['avg_pct']:.1f}% avg  ({stats['pass_rate']:.0f}% pass)",
                bg=p["card_bg"],
                fg=p["text_secondary"],
                font=font_tuple(9),
            ).pack(side="right")

            ProgressBarCanvas(
                s_block,
                percentage=stats["avg_pct"],
                fill_color=color,
                track_color=p["track_bg"],
                parent_bg=p["card_bg"],
                height=10,
            ).pack(fill="x", pady=(4, 0))

        # Class-wise bars inside Subject card bottom if multiple classes are shown
        if len(analysis["class_stats"]) > 1:
            tk.Frame(subj_card.body, bg=p["card_border"], height=1).pack(fill="x", pady=(6, 10))
            tk.Label(
                subj_card.body,
                text="Class-wise Pass Rate",
                bg=p["card_bg"],
                fg=p["text_primary"],
                font=font_tuple(10, "bold"),
                anchor="w",
            ).pack(anchor="w", pady=(0, 6))

            for cls_name, c_stats in analysis["class_stats"].items():
                c_row = tk.Frame(subj_card.body, bg=p["card_bg"])
                c_row.pack(fill="x", pady=(0, 7))
                c_hdr = tk.Frame(c_row, bg=p["card_bg"])
                c_hdr.pack(fill="x")
                tk.Label(
                    c_hdr,
                    text=f"{cls_name} ({c_stats['student_count']} students)",
                    bg=p["card_bg"],
                    fg=p["text_secondary"],
                    font=font_tuple(9),
                ).pack(side="left")
                tk.Label(
                    c_hdr,
                    text=f"{c_stats['pass_rate']:.0f}% Pass  •  {c_stats['avg_pct']:.1f}% Avg",
                    bg=p["card_bg"],
                    fg=p["accent_purple"],
                    font=font_tuple(9, "bold"),
                ).pack(side="right")
                ProgressBarCanvas(
                    c_row,
                    percentage=c_stats["pass_rate"],
                    fill_color=p["accent_purple"],
                    track_color=p["track_bg"],
                    parent_bg=p["card_bg"],
                    height=8,
                ).pack(fill="x", pady=(3, 0))

        chart_card = Card(
            bot_grid,
            palette=p,
            title="Grade Distribution",
            subtitle="Student count across grade tiers (A+ to F)",
        )
        chart_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        chart = BarChartCanvas(chart_card.body, palette=p, height=260)
        chart.pack(fill="both", expand=True)

        grade_colors = {
            "A+": p["accent_green"],
            "A": p["accent_teal"],
            "B": p["accent_blue"],
            "C": p["accent_purple"],
            "D": p["accent_amber"],
            "F": p["accent_red"],
        }
        dist = analysis["grade_distribution"]
        max_count = max(4, max(dist.values(), default=0) + 1)
        chart_items = [
            {
                "label": grade,
                "value": count,
                "color": grade_colors.get(grade, p["accent_blue"]),
            }
            for grade, count in dist.items()
        ]
        chart.set_data(chart_items, max_y=float(max_count))

    def _quick_export_report(self, analysis: dict[str, Any]) -> None:
        """Save a plain-text performance report directly from the dashboard."""
        file_path = filedialog.asksaveasfilename(
            title="Save Performance Report",
            defaultextension=".txt",
            initialfile="gradewise_performance_report.txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not file_path:
            return
        report_text = format_performance_report(analysis, self.app.config)
        Path(file_path).write_text(report_text, encoding="utf-8")
        self.app.show_toast("Performance report exported successfully!", "success")
