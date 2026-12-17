"""Settings view: appearance theme, academic rules, subjects, and data tools."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

from analyzer import normalize_config
from theme import font_tuple
from ui.components import Card, RoundedButton, ScrollableFrame


class SettingsView(tk.Frame):
    """Application configuration, grading rules, theme switcher, and dataset management."""

    def __init__(self, parent: tk.Misc, app: Any) -> None:
        super().__init__(parent, bg=app.palette["app_bg"])
        self.app = app
        self._scroll = ScrollableFrame(self, bg=app.palette["app_bg"])
        self._scroll.pack(fill="both", expand=True)
        self._body = self._scroll.content

        self._school_var = tk.StringVar()
        self._year_var = tk.StringVar()
        self._term_var = tk.StringVar()
        self._max_marks_var = tk.StringVar()
        self._pass_mark_var = tk.StringVar()
        self._min_overall_var = tk.StringVar()
        self._subjects_var = tk.StringVar()
        self._theme_var = tk.StringVar()
        self.refresh()

    def refresh(self, **_kwargs: Any) -> None:
        """Populate settings controls from current config."""
        for child in self._body.winfo_children():
            child.destroy()

        p = self.app.palette
        cfg = self.app.config

        self._school_var.set(cfg["school_name"])
        self._year_var.set(cfg["academic_year"])
        self._term_var.set(cfg["semester"])
        self._max_marks_var.set(f"{cfg['max_marks_per_subject']:g}")
        self._pass_mark_var.set(f"{cfg['pass_mark_per_subject']:g}")
        self._min_overall_var.set(f"{cfg['min_overall_percentage']:g}")
        self._subjects_var.set(", ".join(cfg["subjects"]))
        self._theme_var.set(cfg.get("theme", "light"))

        container = tk.Frame(self._body, bg=p["app_bg"])
        container.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(
            container,
            text="Settings & Grading Configuration",
            bg=p["app_bg"],
            fg=p["text_primary"],
            font=font_tuple(18, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            container,
            text="Customize institution metadata, subjects, passing thresholds, and visual theme",
            bg=p["app_bg"],
            fg=p["text_muted"],
            font=font_tuple(10),
            anchor="w",
        ).pack(anchor="w", pady=(2, 16))

        grid = tk.Frame(container, bg=p["app_bg"])
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1, uniform="set")
        grid.grid_columnconfigure(1, weight=1, uniform="set")

        # Left Card: Institution & Rules
        rules_card = Card(
            grid,
            palette=p,
            title="Academic & Evaluation Rules",
            subtitle="Changes automatically recalculate all student analytics",
        )
        rules_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self._labeled_entry(rules_card.body, "School / Institution Name", self._school_var, p)
        self._labeled_entry(rules_card.body, "Academic Year", self._year_var, p)
        self._labeled_entry(rules_card.body, "Term / Semester", self._term_var, p)

        nums_row = tk.Frame(rules_card.body, bg=p["card_bg"])
        nums_row.pack(fill="x", pady=(0, 10))
        nums_row.grid_columnconfigure(0, weight=1)
        nums_row.grid_columnconfigure(1, weight=1)
        nums_row.grid_columnconfigure(2, weight=1)

        self._mini_num(nums_row, "Max Marks / Subj", self._max_marks_var, 0, p, (0, 8))
        self._mini_num(nums_row, "Pass Mark / Subj", self._pass_mark_var, 1, p, (0, 8))
        self._mini_num(nums_row, "Min Overall %", self._min_overall_var, 2, p, (0, 0))

        self._labeled_entry(
            rules_card.body,
            "Subjects (comma-separated)",
            self._subjects_var,
            p,
        )

        RoundedButton(
            rules_card.body,
            text="Save Settings",
            command=self._save_settings,
            bg_color=p["accent_blue"],
            hover_color=p["accent_blue_hover"],
            parent_bg=p["card_bg"],
            height=38,
            width=145,
        ).pack(anchor="w", pady=(6, 0))

        # Right Column: Theme + Grade Scale + Data Tools
        right_col = tk.Frame(grid, bg=p["app_bg"])
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        theme_card = Card(
            right_col,
            palette=p,
            title="Appearance Theme",
            subtitle="Switch between Light and Dark Mode for GradeWise",
        )
        theme_card.pack(fill="x", pady=(0, 12))

        theme_row = tk.Frame(theme_card.body, bg=p["card_bg"])
        theme_row.pack(fill="x")

        RoundedButton(
            theme_row,
            text="Light Mode",
            command=lambda: self._apply_theme("light"),
            bg_color=p["accent_blue"] if cfg.get("theme") == "light" else p["card_alt_bg"],
            hover_color=p["accent_blue_hover"] if cfg.get("theme") == "light" else p["card_border"],
            fg_color="#FFFFFF" if cfg.get("theme") == "light" else p["text_primary"],
            outline_color="" if cfg.get("theme") == "light" else p["card_border"],
            parent_bg=p["card_bg"],
            height=36,
            width=130,
        ).pack(side="left", padx=(0, 10))

        RoundedButton(
            theme_row,
            text="Dark Mode",
            command=lambda: self._apply_theme("dark"),
            bg_color=p["accent_blue"] if cfg.get("theme") == "dark" else p["card_alt_bg"],
            hover_color=p["accent_blue_hover"] if cfg.get("theme") == "dark" else p["card_border"],
            fg_color="#FFFFFF" if cfg.get("theme") == "dark" else p["text_primary"],
            outline_color="" if cfg.get("theme") == "dark" else p["card_border"],
            parent_bg=p["card_bg"],
            height=36,
            width=130,
        ).pack(side="left")

        scale_card = Card(
            right_col,
            palette=p,
            title="Grading Scale Rubric",
            subtitle="Percentage thresholds used to assign letter grades",
        )
        scale_card.pack(fill="x", pady=(0, 12))

        for entry in cfg["grade_scale"]:
            row = tk.Frame(scale_card.body, bg=p["card_alt_bg"], highlightbackground=p["card_border"], highlightthickness=1)
            row.pack(fill="x", pady=(0, 5))
            r_in = tk.Frame(row, bg=p["card_alt_bg"])
            r_in.pack(fill="x", padx=10, pady=5)
            tk.Label(
                r_in,
                text=entry["grade"],
                bg=p["accent_blue_soft"],
                fg=p["accent_blue"],
                font=font_tuple(9, "bold"),
                width=4,
                pady=1,
            ).pack(side="left", padx=(0, 10))
            thresh = f"Fail (< {cfg['pass_mark_per_subject']:g} or < {cfg['min_overall_percentage']:g}%)" if entry["grade"] == "F" else f">= {float(entry['min_pct']):g}%"
            tk.Label(
                r_in,
                text=thresh,
                bg=p["card_alt_bg"],
                fg=p["text_primary"],
                font=font_tuple(9, "bold"),
            ).pack(side="left")
            tk.Label(
                r_in,
                text=entry["remark"],
                bg=p["card_alt_bg"],
                fg=p["text_muted"],
                font=font_tuple(9),
            ).pack(side="right")

        data_card = Card(
            right_col,
            palette=p,
            title="Dataset Utilities",
            subtitle="Reset sample dataset or clear stored student records",
        )
        data_card.pack(fill="x")

        d_btns = tk.Frame(data_card.body, bg=p["card_bg"])
        d_btns.pack(fill="x")

        RoundedButton(
            d_btns,
            text="Load Demo Dataset (12)",
            command=self._restore_demo,
            bg_color=p["accent_teal"],
            hover_color=p["accent_teal_hover"],
            parent_bg=p["card_bg"],
            height=36,
            width=175,
            font_size=9,
        ).pack(side="left", padx=(0, 10))

        RoundedButton(
            d_btns,
            text="Clear All Students",
            command=self._clear_all,
            bg_color=p["accent_red"],
            hover_color=p["accent_red_hover"],
            parent_bg=p["card_bg"],
            height=36,
            width=145,
            font_size=9,
        ).pack(side="left")

    def _labeled_entry(self, parent: tk.Misc, label: str, var: tk.StringVar, p: dict[str, str]) -> None:
        tk.Label(
            parent,
            text=label,
            bg=p["card_bg"],
            fg=p["text_secondary"],
            font=font_tuple(9, "bold"),
            anchor="w",
        ).pack(anchor="w", pady=(0, 4))
        tk.Entry(
            parent,
            textvariable=var,
            bg=p["input_bg"],
            fg=p["text_primary"],
            insertbackground=p["text_primary"],
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=p["input_border"],
            highlightcolor=p["accent_blue"],
            font=font_tuple(10),
        ).pack(fill="x", ipady=5, pady=(0, 10))

    def _mini_num(
        self,
        parent: tk.Misc,
        label: str,
        var: tk.StringVar,
        col: int,
        p: dict[str, str],
        padx: tuple[int, int],
    ) -> None:
        box = tk.Frame(parent, bg=p["card_bg"])
        box.grid(row=0, column=col, sticky="ew", padx=padx)
        tk.Label(
            box,
            text=label,
            bg=p["card_bg"],
            fg=p["text_secondary"],
            font=font_tuple(8, "bold"),
            anchor="w",
        ).pack(anchor="w", pady=(0, 4))
        tk.Entry(
            box,
            textvariable=var,
            bg=p["input_bg"],
            fg=p["text_primary"],
            insertbackground=p["text_primary"],
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground=p["input_border"],
            highlightcolor=p["accent_blue"],
            font=font_tuple(10),
        ).pack(fill="x", ipady=5)

    def _save_settings(self) -> None:
        try:
            max_m = float(self._max_marks_var.get().strip())
            pass_m = float(self._pass_mark_var.get().strip())
            min_pct = float(self._min_overall_var.get().strip())
        except ValueError:
            messagebox.showerror("Invalid Settings", "Max Marks, Pass Mark, and Minimum Overall % must be numbers.")
            return

        if max_m <= 0 or pass_m < 0 or pass_m > max_m or min_pct < 0 or min_pct > 100:
            messagebox.showerror("Invalid Thresholds", "Ensure 0 <= Pass Mark <= Max Marks and 0 <= Min Overall % <= 100.")
            return

        subjects = [s.strip() for s in self._subjects_var.get().split(",") if s.strip()]
        if not subjects:
            messagebox.showerror("Invalid Subjects", "Enter at least one subject name separated by commas.")
            return

        updated = dict(self.app.config)
        updated.update(
            {
                "school_name": self._school_var.get().strip() or "Sunrise Academy",
                "academic_year": self._year_var.get().strip() or "2025-2026",
                "semester": self._term_var.get().strip() or "First Terminal",
                "max_marks_per_subject": max_m,
                "pass_mark_per_subject": pass_m,
                "min_overall_percentage": min_pct,
                "subjects": subjects,
            }
        )
        self.app.update_config(normalize_config(updated))
        self.app.show_toast("Settings saved & applied!", "success")

    def _apply_theme(self, mode: str) -> None:
        if self.app.config.get("theme") == mode:
            return
        updated = dict(self.app.config)
        updated["theme"] = mode
        self.app.update_config(normalize_config(updated))

    def _restore_demo(self) -> None:
        if messagebox.askyesno("Restore Demo Dataset", "Replace current student list with the 12 sample student records?"):
            self.app.reset_sample_data()

    def _clear_all(self) -> None:
        if messagebox.askyesno("Clear All Students", "Delete ALL student records? This cannot be undone."):
            self.app.clear_all_students()
