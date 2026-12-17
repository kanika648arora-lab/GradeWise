"""Add / Edit Student and Marks Entry view with live grade calculation preview."""

from __future__ import annotations

import random
import tkinter as tk
from tkinter import ttk
from typing import Any

from analyzer import analyze_student, get_available_classes, validate_marks
from theme import font_tuple
from ui.components import Card, ProgressBarCanvas, RoundedButton, ScrollableFrame


class AddStudentView(tk.Frame):
    """Form view for entering or editing student details and subject marks."""

    def __init__(self, parent: tk.Misc, app: Any) -> None:
        super().__init__(parent, bg=app.palette["app_bg"])
        self.app = app
        self._editing_roll: str | None = None
        self._roll_var = tk.StringVar()
        self._name_var = tk.StringVar()
        self._class_var = tk.StringVar()
        self._subject_vars: dict[str, tk.StringVar] = {}
        self._subject_status_labels: dict[str, tk.Label] = {}

        self._scroll = ScrollableFrame(self, bg=app.palette["app_bg"])
        self._scroll.pack(fill="both", expand=True)
        self._body = self._scroll.content
        self._preview_container: tk.Frame | None = None
        self._error_lbl: tk.Label | None = None
        self._save_btn: RoundedButton | None = None
        self._roll_var.trace_add("write", lambda *_args: self._update_live_preview())
        self._name_var.trace_add("write", lambda *_args: self._update_live_preview())
        self.refresh()

    def refresh(self, roll_no: str | None = None, **_kwargs: Any) -> None:
        """Rebuild form fields, optionally prefilling an existing student for editing."""
        self._preview_container = None
        self._error_lbl = None
        self._save_btn = None
        self._subject_status_labels = {}
        for child in self._body.winfo_children():
            child.destroy()

        p = self.app.palette
        config = self.app.config
        subjects: list[str] = config["subjects"]

        self._editing_roll = roll_no
        existing_student: dict[str, Any] | None = None
        if roll_no is not None:
            for s in self.app.students:
                if str(s.get("roll_no")) == str(roll_no):
                    existing_student = s
                    break

        if existing_student is not None:
            self._roll_var.set(str(existing_student["roll_no"]))
            self._name_var.set(str(existing_student["name"]))
            self._class_var.set(str(existing_student["class_name"]))
        else:
            self._roll_var.set(self._suggest_next_roll())
            self._name_var.set("")
            classes = get_available_classes(self.app.students)
            self._class_var.set(classes[0] if classes else "Class 10-A")

        self._subject_vars = {}
        self._subject_status_labels = {}
        for subj in subjects:
            var = tk.StringVar()
            if existing_student is not None:
                mark_val = existing_student.get("marks", {}).get(subj, "")
                var.set("" if mark_val == "" else f"{float(mark_val):g}")
            var.trace_add("write", lambda *_args: self._update_live_preview())
            self._subject_vars[subj] = var

        container = tk.Frame(self._body, bg=p["app_bg"])
        container.pack(fill="both", expand=True, padx=24, pady=20)

        # Page Header
        hdr = tk.Frame(container, bg=p["app_bg"])
        hdr.pack(fill="x", pady=(0, 16))
        heading = "Edit Student Marks" if existing_student else "Add Student & Marks Entry"
        sub_txt = (
            f"Updating record for Roll #{existing_student['roll_no']} ({existing_student['name']})"
            if existing_student
            else "Enter student details and subject marks — grades and pass/fail status update live."
        )
        tk.Label(
            hdr,
            text=heading,
            bg=p["app_bg"],
            fg=p["text_primary"],
            font=font_tuple(18, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            hdr,
            text=sub_txt,
            bg=p["app_bg"],
            fg=p["text_muted"],
            font=font_tuple(10),
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        # Two-column layout
        grid = tk.Frame(container, bg=p["app_bg"])
        grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure(0, weight=3, uniform="form_cols")
        grid.grid_columnconfigure(1, weight=2, uniform="form_cols")

        # Left Card: Form
        form_card = Card(
            grid,
            palette=p,
            title="Student & Marks Form",
            subtitle=f"Marks range: 0 to {config['max_marks_per_subject']:g}  |  Pass mark: {config['pass_mark_per_subject']:g}",
        )
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        meta_grid = tk.Frame(form_card.body, bg=p["card_bg"])
        meta_grid.pack(fill="x", pady=(0, 14))
        meta_grid.grid_columnconfigure(0, weight=1)
        meta_grid.grid_columnconfigure(1, weight=2)
        meta_grid.grid_columnconfigure(2, weight=1)

        self._make_field(meta_grid, "Roll No *", self._roll_var, col=0, padx=(0, 8))
        self._make_field(meta_grid, "Full Name *", self._name_var, col=1, padx=(0, 8))

        cls_frame = tk.Frame(meta_grid, bg=p["card_bg"])
        cls_frame.grid(row=0, column=2, sticky="ew")
        tk.Label(
            cls_frame,
            text="Class / Section *",
            bg=p["card_bg"],
            fg=p["text_secondary"],
            font=font_tuple(9, "bold"),
            anchor="w",
        ).pack(anchor="w", pady=(0, 4))
        class_choices = get_available_classes(self.app.students) or ["Class 10-A", "Class 10-B", "Class 10-C"]
        cls_combo = ttk.Combobox(
            cls_frame,
            textvariable=self._class_var,
            values=class_choices,
            style="App.TCombobox",
        )
        cls_combo.pack(fill="x")

        tk.Frame(form_card.body, bg=p["card_border"], height=1).pack(fill="x", pady=(2, 12))

        tk.Label(
            form_card.body,
            text="Subject Marks",
            bg=p["card_bg"],
            fg=p["text_primary"],
            font=font_tuple(11, "bold"),
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))

        for subj in subjects:
            row = tk.Frame(
                form_card.body,
                bg=p["card_alt_bg"],
                highlightbackground=p["card_border"],
                highlightthickness=1,
            )
            row.pack(fill="x", pady=(0, 8))
            inner = tk.Frame(row, bg=p["card_alt_bg"])
            inner.pack(fill="x", padx=12, pady=8)

            tk.Label(
                inner,
                text=subj,
                bg=p["card_alt_bg"],
                fg=p["text_primary"],
                font=font_tuple(10, "bold"),
                width=20,
                anchor="w",
            ).pack(side="left")

            entry = tk.Entry(
                inner,
                textvariable=self._subject_vars[subj],
                bg=p["input_bg"],
                fg=p["text_primary"],
                insertbackground=p["text_primary"],
                relief="solid",
                bd=1,
                highlightthickness=1,
                highlightbackground=p["input_border"],
                highlightcolor=p["accent_blue"],
                font=font_tuple(10),
                width=10,
                justify="center",
            )
            entry.pack(side="left", padx=(8, 8), ipady=4)

            tk.Label(
                inner,
                text=f"/ {config['max_marks_per_subject']:g}",
                bg=p["card_alt_bg"],
                fg=p["text_muted"],
                font=font_tuple(9),
            ).pack(side="left")

            status_lbl = tk.Label(
                inner,
                text="—",
                bg=p["card_alt_bg"],
                fg=p["text_muted"],
                font=font_tuple(9, "bold"),
                padx=8,
                pady=2,
            )
            status_lbl.pack(side="right")
            self._subject_status_labels[subj] = status_lbl

        self._error_lbl = tk.Label(
            form_card.body,
            text="",
            bg=p["card_bg"],
            fg=p["accent_red"],
            font=font_tuple(9, "bold"),
            anchor="w",
            wraplength=480,
            justify="left",
        )
        self._error_lbl.pack(fill="x", pady=(6, 8))

        btn_bar = tk.Frame(form_card.body, bg=p["card_bg"])
        btn_bar.pack(fill="x", pady=(4, 0))

        save_text = "Update Student" if existing_student else "Save Student"
        self._save_btn = RoundedButton(
            btn_bar,
            text=save_text,
            command=self._handle_save,
            bg_color=p["accent_blue"],
            hover_color=p["accent_blue_hover"],
            parent_bg=p["card_bg"],
            height=38,
            width=145,
        )
        self._save_btn.pack(side="left", padx=(0, 10))

        RoundedButton(
            btn_bar,
            text="Auto-Fill Sample",
            command=self._fill_sample_marks,
            bg_color=p["accent_purple"],
            hover_color=p["accent_purple_hover"],
            parent_bg=p["card_bg"],
            height=38,
            width=145,
        ).pack(side="left", padx=(0, 10))

        RoundedButton(
            btn_bar,
            text="Cancel" if existing_student else "Clear Form",
            command=self._reset_form,
            bg_color=p["card_alt_bg"],
            hover_color=p["card_border"],
            fg_color=p["text_primary"],
            outline_color=p["card_border"],
            parent_bg=p["card_bg"],
            height=38,
            width=115,
        ).pack(side="left")

        # Right Card: Live Grade Preview
        preview_card = Card(
            grid,
            palette=p,
            title="Live Grade Preview",
            subtitle="Real-time academic evaluation as marks are entered",
        )
        preview_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self._preview_container = preview_card.body
        self._update_live_preview()

    def _make_field(
        self,
        parent: tk.Misc,
        label: str,
        var: tk.StringVar,
        col: int,
        padx: tuple[int, int] = (0, 0),
    ) -> None:
        p = self.app.palette
        box = tk.Frame(parent, bg=p["card_bg"])
        box.grid(row=0, column=col, sticky="ew", padx=padx)
        tk.Label(
            box,
            text=label,
            bg=p["card_bg"],
            fg=p["text_secondary"],
            font=font_tuple(9, "bold"),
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

    def _suggest_next_roll(self) -> str:
        numeric_rolls: list[int] = []
        for s in self.app.students:
            try:
                numeric_rolls.append(int(str(s.get("roll_no", "")).strip()))
            except ValueError:
                continue
        return str(max(numeric_rolls) + 1) if numeric_rolls else "101"

    def _fill_sample_marks(self) -> None:
        max_m = int(self.app.config["max_marks_per_subject"])
        if not self._name_var.get().strip():
            sample_names = ["Neha Kapoor", "Siddharth Rao", "Tara Chatterjee", "Karan Malhotra", "Riya Nair"]
            self._name_var.set(random.choice(sample_names))
        for subj, var in self._subject_vars.items():
            low = max(30, int(max_m * 0.42))
            high = min(max_m, int(max_m * 0.96))
            var.set(str(random.randint(low, high)))

    def _reset_form(self) -> None:
        if self._editing_roll is not None:
            self.app.navigate("records")
            return
        self._roll_var.set(self._suggest_next_roll())
        self._name_var.set("")
        for var in self._subject_vars.values():
            var.set("")
        if self._error_lbl:
            self._error_lbl.configure(text="")

    def _update_live_preview(self) -> None:
        if (
            not self.winfo_exists()
            or self._preview_container is None
            or not self._preview_container.winfo_exists()
        ):
            return
        for child in self._preview_container.winfo_children():
            child.destroy()

        p = self.app.palette
        config = self.app.config
        subjects: list[str] = config["subjects"]
        max_marks = float(config["max_marks_per_subject"])
        pass_mark = float(config["pass_mark_per_subject"])

        raw_marks: dict[str, str] = {}
        for subj in subjects:
            raw_val = self._subject_vars[subj].get().strip()
            raw_marks[subj] = raw_val
            lbl = self._subject_status_labels.get(subj)
            if lbl is None or not lbl.winfo_exists():
                continue
            if raw_val == "":
                lbl.configure(text="Required", bg=p["card_alt_bg"], fg=p["text_muted"])
            else:
                try:
                    num = float(raw_val)
                    if num < 0 or num > max_marks:
                        lbl.configure(text="Out of range", bg=p["accent_red_soft"], fg=p["accent_red"])
                    elif num < pass_mark:
                        lbl.configure(text="Fail", bg=p["accent_red_soft"], fg=p["accent_red"])
                    else:
                        lbl.configure(text="Pass", bg=p["accent_green_soft"], fg=p["accent_green"])
                except ValueError:
                    lbl.configure(text="Invalid", bg=p["accent_red_soft"], fg=p["accent_red"])

        is_valid, cleaned_marks, errors = validate_marks(raw_marks, subjects, max_marks)

        if not is_valid:
            # Show partial live preview for numeric values entered so far
            partial_marks: dict[str, float] = {}
            for subj, val in raw_marks.items():
                try:
                    num = float(val)
                    if 0 <= num <= max_marks:
                        partial_marks[subj] = num
                except ValueError:
                    pass

            box = tk.Frame(self._preview_container, bg=p["card_alt_bg"], highlightbackground=p["card_border"], highlightthickness=1)
            box.pack(fill="x", pady=(0, 12))
            inner = tk.Frame(box, bg=p["card_alt_bg"])
            inner.pack(fill="x", padx=14, pady=14)

            tk.Label(
                inner,
                text="Enter valid marks for all subjects",
                bg=p["card_alt_bg"],
                fg=p["text_primary"],
                font=font_tuple(11, "bold"),
                anchor="w",
            ).pack(anchor="w")
            tk.Label(
                inner,
                text=f"{len(partial_marks)} of {len(subjects)} subjects filled so far.",
                bg=p["card_alt_bg"],
                fg=p["text_muted"],
                font=font_tuple(9),
                anchor="w",
            ).pack(anchor="w", pady=(3, 0))

            if partial_marks:
                running_sum = sum(partial_marks.values())
                tk.Label(
                    inner,
                    text=f"Running Total: {running_sum:g} / {len(partial_marks) * max_marks:g}",
                    bg=p["card_alt_bg"],
                    fg=p["accent_blue"],
                    font=font_tuple(10, "bold"),
                    anchor="w",
                ).pack(anchor="w", pady=(8, 0))
            return

        temp_student = {
            "roll_no": self._roll_var.get().strip() or "—",
            "name": self._name_var.get().strip() or "New Student",
            "class_name": self._class_var.get().strip() or "General",
            "marks": cleaned_marks,
        }
        result = analyze_student(temp_student, config)

        banner_bg = p["accent_green_soft"] if result["passed"] else p["accent_red_soft"]
        banner_fg = p["accent_green"] if result["passed"] else p["accent_red"]

        hero = tk.Frame(
            self._preview_container,
            bg=banner_bg,
            highlightbackground=banner_fg,
            highlightthickness=1,
        )
        hero.pack(fill="x", pady=(0, 12))
        hero_inner = tk.Frame(hero, bg=banner_bg)
        hero_inner.pack(fill="x", padx=14, pady=12)

        top_h = tk.Frame(hero_inner, bg=banner_bg)
        top_h.pack(fill="x")

        tk.Label(
            top_h,
            text=f"Grade {result['grade']}",
            bg=banner_fg,
            fg="#FFFFFF",
            font=font_tuple(16, "bold"),
            padx=12,
            pady=4,
        ).pack(side="left")

        pct_box = tk.Frame(top_h, bg=banner_bg)
        pct_box.pack(side="right", anchor="e")
        tk.Label(
            pct_box,
            text=f"{result['percentage']:.1f}%",
            bg=banner_bg,
            fg=banner_fg,
            font=font_tuple(18, "bold"),
            anchor="e",
        ).pack(anchor="e")
        tk.Label(
            pct_box,
            text=result["status"].upper(),
            bg=banner_bg,
            fg=banner_fg,
            font=font_tuple(9, "bold"),
            anchor="e",
        ).pack(anchor="e")

        tk.Label(
            hero_inner,
            text=f"{result['remark']}  •  {result['status_reason']}",
            bg=banner_bg,
            fg=p["text_primary"],
            font=font_tuple(9, "bold"),
            wraplength=320,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(10, 0))

        # Summary metrics
        metrics = [
            ("Total Marks", f"{result['total']:g} / {result['max_total']:g}"),
            ("Average Mark", f"{result['average']:.2f}"),
        ]
        if result["strongest_subject"]:
            s_name, s_val = result["strongest_subject"]
            metrics.append(("Strongest Subject", f"{s_name} ({s_val:g})"))
        if result["weakest_subject"]:
            w_name, w_val = result["weakest_subject"]
            metrics.append(("Weakest Subject", f"{w_name} ({w_val:g})"))

        for k, v in metrics:
            m_row = tk.Frame(self._preview_container, bg=p["card_bg"])
            m_row.pack(fill="x", pady=3)
            tk.Label(
                m_row,
                text=k,
                bg=p["card_bg"],
                fg=p["text_muted"],
                font=font_tuple(9),
            ).pack(side="left")
            tk.Label(
                m_row,
                text=v,
                bg=p["card_bg"],
                fg=p["text_primary"],
                font=font_tuple(9, "bold"),
            ).pack(side="right")

        tk.Frame(self._preview_container, bg=p["card_border"], height=1).pack(fill="x", pady=10)

        for subj, mark in result["marks"].items():
            pct = (mark / max_marks) * 100.0 if max_marks else 0.0
            fill = p["accent_red"] if mark < pass_mark else p["accent_blue"]
            s_row = tk.Frame(self._preview_container, bg=p["card_bg"])
            s_row.pack(fill="x", pady=(0, 8))
            lbl_row = tk.Frame(s_row, bg=p["card_bg"])
            lbl_row.pack(fill="x")
            tk.Label(
                lbl_row,
                text=subj,
                bg=p["card_bg"],
                fg=p["text_secondary"],
                font=font_tuple(9),
            ).pack(side="left")
            tk.Label(
                lbl_row,
                text=f"{mark:g} / {max_marks:g}",
                bg=p["card_bg"],
                fg=p["text_primary"],
                font=font_tuple(9, "bold"),
            ).pack(side="right")
            ProgressBarCanvas(
                s_row,
                percentage=pct,
                fill_color=fill,
                track_color=p["track_bg"],
                parent_bg=p["card_bg"],
                height=7,
            ).pack(fill="x", pady=(3, 0))

    def _handle_save(self) -> None:
        roll_no = self._roll_var.get().strip()
        name = self._name_var.get().strip()
        class_name = self._class_var.get().strip() or "Class 10-A"
        config = self.app.config

        if not roll_no or not name:
            if self._error_lbl:
                self._error_lbl.configure(text="Roll No and Student Full Name are required.")
            return

        raw_marks = {subj: var.get().strip() for subj, var in self._subject_vars.items()}
        is_valid, cleaned_marks, errors = validate_marks(
            raw_marks,
            config["subjects"],
            float(config["max_marks_per_subject"]),
        )
        if not is_valid:
            if self._error_lbl:
                self._error_lbl.configure(text=errors[0])
            return

        student_payload = {
            "roll_no": roll_no,
            "name": name,
            "class_name": class_name,
            "marks": cleaned_marks,
        }
        ok, msg = self.app.upsert_student(student_payload, original_roll=self._editing_roll)
        if not ok:
            if self._error_lbl:
                self._error_lbl.configure(text=msg)
            return

        if self._error_lbl:
            self._error_lbl.configure(text="")
        self.app.navigate("analyze", roll_no=roll_no)
