"""Main Tkinter application entry point for GradeWise."""

from __future__ import annotations

import ctypes
import sys
import tkinter as tk
from pathlib import Path
from typing import Any

from analyzer import create_sample_students, load_data, save_data
from theme import configure_ttk_styles, font_tuple, get_palette
from ui.add_student_view import AddStudentView
from ui.analyze_view import AnalyzeResultsView
from ui.components import IconBadge, RoundedButton
from ui.dashboard_view import DashboardView
from ui.records_view import StudentRecordsView
from ui.reports_view import ReportsView
from ui.settings_view import SettingsView

DATA_FILE = Path(__file__).resolve().parent / "data" / "students.json"

NAV_ITEMS: list[tuple[str, str, str]] = [
    ("dashboard", "Dashboard", "◫"),
    ("add_student", "Add Student", "＋"),
    ("analyze", "Analyze Results", "◧"),
    ("records", "Student Records", "▤"),
    ("reports", "Reports", "◩"),
    ("settings", "Settings", "⚙"),
]


class GradeWiseApp:
    """Desktop Tkinter application controller and persistent sidebar shell."""

    def __init__(self, root: tk.Tk, data_path: Path = DATA_FILE) -> None:
        self.root = root
        self.data_path = data_path
        self.students, self.config = load_data(self.data_path)
        self.palette = get_palette(self.config.get("theme", "light"))

        self._active_view_key: str = "dashboard"
        self._views: dict[str, tk.Frame] = {}
        self._nav_buttons: dict[str, tuple[tk.Frame, tk.Frame, tk.Label, tk.Label]] = {}
        self._content_area: tk.Frame | None = None
        self._topbar_title_lbl: tk.Label | None = None
        self._student_badge_lbl: tk.Label | None = None
        self._toast_lbl: tk.Label | None = None
        self._toast_after_id: str | None = None

        self.root.title("GradeWise — Student Management System")
        self.root.geometry("1260x780")
        self.root.minsize(1020, 650)

        self._build_shell()
        self.navigate("dashboard")

    def _build_shell(self) -> None:
        """Build or rebuild the sidebar, topbar, and content container."""
        for child in self.root.winfo_children():
            child.destroy()

        self._views.clear()
        self._nav_buttons.clear()
        self.palette = get_palette(self.config.get("theme", "light"))
        p = self.palette

        self.root.configure(bg=p["app_bg"])
        configure_ttk_styles(self.root, p)

        # Persistent Left Sidebar
        sidebar = tk.Frame(self.root, bg=p["sidebar_bg"], width=236)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Brand Header
        brand = tk.Frame(sidebar, bg=p["sidebar_header_bg"])
        brand.pack(fill="x", pady=(0, 14))
        brand_inner = tk.Frame(brand, bg=p["sidebar_header_bg"])
        brand_inner.pack(fill="x", padx=16, pady=16)

        IconBadge(
            brand_inner,
            icon_kind="cap",
            bg_color=p["sidebar_active"],
            fg_color="#FFFFFF",
            parent_bg=p["sidebar_header_bg"],
            size=40,
        ).pack(side="left", padx=(0, 10))

        brand_txt = tk.Frame(brand_inner, bg=p["sidebar_header_bg"])
        brand_txt.pack(side="left", fill="x")
        tk.Label(
            brand_txt,
            text="GradeWise",
            bg=p["sidebar_header_bg"],
            fg="#FFFFFF",
            font=font_tuple(13, "bold"),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            brand_txt,
            text="Student Grade System",
            bg=p["sidebar_header_bg"],
            fg=p["sidebar_text"],
            font=font_tuple(8),
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            sidebar,
            text="NAVIGATION",
            bg=p["sidebar_bg"],
            fg=p["sidebar_text"],
            font=font_tuple(8, "bold"),
            anchor="w",
        ).pack(fill="x", padx=18, pady=(2, 8))

        for key, label, icon_char in NAV_ITEMS:
            row = tk.Frame(sidebar, bg=p["sidebar_bg"], cursor="hand2")
            row.pack(fill="x", padx=10, pady=2)

            indicator = tk.Frame(row, bg=p["sidebar_bg"], width=4)
            indicator.pack(side="left", fill="y", pady=4)

            icon_lbl = tk.Label(
                row,
                text=icon_char,
                bg=p["sidebar_bg"],
                fg=p["sidebar_text"],
                font=font_tuple(11),
                width=3,
                anchor="center",
            )
            icon_lbl.pack(side="left", pady=9)

            text_lbl = tk.Label(
                row,
                text=label,
                bg=p["sidebar_bg"],
                fg=p["sidebar_text"],
                font=font_tuple(10),
                anchor="w",
            )
            text_lbl.pack(side="left", fill="x", expand=True, pady=9)

            self._nav_buttons[key] = (row, indicator, icon_lbl, text_lbl)

            for widget in (row, indicator, icon_lbl, text_lbl):
                widget.bind("<Button-1>", lambda _e, k=key: self.navigate(k))
                widget.bind("<Enter>", lambda _e, k=key: self._on_nav_hover(k, True))
                widget.bind("<Leave>", lambda _e, k=key: self._on_nav_hover(k, False))

        # Sidebar Footer
        footer = tk.Frame(sidebar, bg=p["sidebar_bg"])
        footer.pack(side="bottom", fill="x", padx=14, pady=16)

        next_theme_label = "Switch to Dark Mode" if p["name"] == "light" else "Switch to Light Mode"
        RoundedButton(
            footer,
            text=next_theme_label,
            command=self.toggle_theme,
            bg_color=p["sidebar_hover"],
            hover_color=p["sidebar_active"],
            fg_color="#FFFFFF",
            parent_bg=p["sidebar_bg"],
            height=34,
            font_size=9,
        ).pack(fill="x", pady=(0, 10))

        tk.Label(
            footer,
            text="Week 1 Python Assignment\nTkinter Desktop Edition",
            bg=p["sidebar_bg"],
            fg=p["sidebar_text"],
            font=font_tuple(8),
            justify="left",
            anchor="w",
        ).pack(anchor="w")

        # Main Right Area (Topbar + Content)
        main_area = tk.Frame(self.root, bg=p["app_bg"])
        main_area.pack(side="right", fill="both", expand=True)

        topbar = tk.Frame(main_area, bg=p["topbar_bg"], height=56)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        tk.Frame(main_area, bg=p["card_border"], height=1).pack(fill="x")

        tb_inner = tk.Frame(topbar, bg=p["topbar_bg"])
        tb_inner.pack(fill="both", expand=True, padx=24)

        self._topbar_title_lbl = tk.Label(
            tb_inner,
            text="Dashboard",
            bg=p["topbar_bg"],
            fg=p["text_primary"],
            font=font_tuple(13, "bold"),
        )
        self._topbar_title_lbl.pack(side="left", pady=14)

        right_tb = tk.Frame(tb_inner, bg=p["topbar_bg"])
        right_tb.pack(side="right", pady=10)

        self._toast_lbl = tk.Label(
            right_tb,
            text="",
            bg=p["topbar_bg"],
            fg=p["accent_green"],
            font=font_tuple(9, "bold"),
            padx=10,
            pady=4,
        )
        self._toast_lbl.pack(side="left", padx=(0, 12))

        self._student_badge_lbl = tk.Label(
            right_tb,
            text=f"{len(self.students)} Students",
            bg=p["accent_blue_soft"],
            fg=p["accent_blue"],
            font=font_tuple(9, "bold"),
            padx=10,
            pady=4,
        )
        self._student_badge_lbl.pack(side="left", padx=(0, 10))

        RoundedButton(
            right_tb,
            text="+ Add Student",
            command=lambda: self.navigate("add_student"),
            bg_color=p["accent_blue"],
            hover_color=p["accent_blue_hover"],
            parent_bg=p["topbar_bg"],
            height=32,
            width=116,
            font_size=9,
        ).pack(side="left")

        self._content_area = tk.Frame(main_area, bg=p["app_bg"])
        self._content_area.pack(fill="both", expand=True)

        # Register Views
        view_classes = {
            "dashboard": DashboardView,
            "add_student": AddStudentView,
            "analyze": AnalyzeResultsView,
            "records": StudentRecordsView,
            "reports": ReportsView,
            "settings": SettingsView,
        }
        for key, cls in view_classes.items():
            view = cls(self._content_area, self)
            self._views[key] = view

    def _on_nav_hover(self, key: str, entering: bool) -> None:
        if key == self._active_view_key:
            return
        p = self.palette
        row, indicator, icon_lbl, text_lbl = self._nav_buttons[key]
        bg = p["sidebar_hover"] if entering else p["sidebar_bg"]
        fg = "#FFFFFF" if entering else p["sidebar_text"]
        row.configure(bg=bg)
        indicator.configure(bg=bg)
        icon_lbl.configure(bg=bg, fg=fg)
        text_lbl.configure(bg=bg, fg=fg)

    def _update_nav_styles(self) -> None:
        p = self.palette
        for key, (row, indicator, icon_lbl, text_lbl) in self._nav_buttons.items():
            is_active = key == self._active_view_key
            bg = p["sidebar_active"] if is_active else p["sidebar_bg"]
            fg = p["sidebar_text_active"] if is_active else p["sidebar_text"]
            weight = "bold" if is_active else "normal"
            row.configure(bg=bg)
            indicator.configure(bg="#FFFFFF" if is_active else bg)
            icon_lbl.configure(bg=bg, fg=fg)
            text_lbl.configure(bg=bg, fg=fg, font=font_tuple(10, weight))

    def _update_header_meta(self) -> None:
        titles = {key: label for key, label, _icon in NAV_ITEMS}
        if self._topbar_title_lbl:
            self._topbar_title_lbl.configure(text=titles.get(self._active_view_key, "Dashboard"))
        if self._student_badge_lbl:
            self._student_badge_lbl.configure(text=f"{len(self.students)} Students")

    def navigate(self, view_key: str, **kwargs: Any) -> None:
        """Switch to the specified view and refresh its contents."""
        if view_key not in self._views:
            return
        self._active_view_key = view_key
        for key, frame in self._views.items():
            if key == view_key:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()

        self._update_nav_styles()
        self._update_header_meta()

        target_view = self._views[view_key]
        if hasattr(target_view, "refresh"):
            target_view.refresh(**kwargs)

    def show_toast(self, message: str, kind: str = "info") -> None:
        """Display a temporary status message in the top bar."""
        if self._toast_lbl is None:
            return
        p = self.palette
        if kind == "success":
            bg, fg = p["accent_green_soft"], p["accent_green"]
        elif kind == "warning":
            bg, fg = p["accent_amber_soft"], p["accent_amber"]
        else:
            bg, fg = p["accent_blue_soft"], p["accent_blue"]

        self._toast_lbl.configure(text=message, bg=bg, fg=fg)
        if self._toast_after_id is not None:
            self.root.after_cancel(self._toast_after_id)
        self._toast_after_id = self.root.after(3200, self._clear_toast)

    def _clear_toast(self) -> None:
        if self._toast_lbl and self._toast_lbl.winfo_exists():
            self._toast_lbl.configure(text="", bg=self.palette["topbar_bg"])
        self._toast_after_id = None

    def upsert_student(
        self,
        student_data: dict[str, Any],
        original_roll: str | None = None,
    ) -> tuple[bool, str]:
        """Insert a new student or update an existing one by roll number."""
        new_roll = str(student_data["roll_no"]).strip()
        existing_rolls = {str(s["roll_no"]).strip() for s in self.students}

        if original_roll is None:
            if new_roll in existing_rolls:
                return False, f"Roll No '{new_roll}' already exists. Use a unique Roll No."
            self.students.append(student_data)
            msg = f"Added {student_data['name']} (Roll #{new_roll})."
        else:
            if new_roll != original_roll and new_roll in existing_rolls:
                return False, f"Cannot rename Roll No to '{new_roll}' because it already exists."
            for idx, s in enumerate(self.students):
                if str(s["roll_no"]).strip() == original_roll:
                    self.students[idx] = student_data
                    break
            msg = f"Updated {student_data['name']} (Roll #{new_roll})."

        save_data(self.data_path, self.students, self.config)
        self._update_header_meta()
        self.show_toast(msg, "success")
        return True, msg

    def delete_students(self, roll_numbers: list[str]) -> int:
        """Delete students matching the supplied roll numbers."""
        target_set = {str(r).strip() for r in roll_numbers}
        before = len(self.students)
        self.students = [s for s in self.students if str(s["roll_no"]).strip() not in target_set]
        removed = before - len(self.students)
        if removed:
            save_data(self.data_path, self.students, self.config)
            self._update_header_meta()
            self.show_toast(f"Deleted {removed} student record(s).", "info")
        return removed

    def import_students(self, records: list[dict[str, Any]]) -> tuple[int, int]:
        """Merge imported student records by roll_no, returning (added, updated)."""
        by_roll = {str(s["roll_no"]).strip(): idx for idx, s in enumerate(self.students)}
        added = 0
        updated = 0
        for rec in records:
            roll = str(rec["roll_no"]).strip()
            if roll in by_roll:
                self.students[by_roll[roll]] = rec
                updated += 1
            else:
                by_roll[roll] = len(self.students)
                self.students.append(rec)
                added += 1

        save_data(self.data_path, self.students, self.config)
        self._update_header_meta()
        return added, updated

    def update_config(self, new_config: dict[str, Any]) -> None:
        """Persist updated configuration and rebuild shell if theme changed."""
        old_theme = self.config.get("theme", "light")
        self.config = new_config
        save_data(self.data_path, self.students, self.config)

        current_view = self._active_view_key
        if new_config.get("theme", "light") != old_theme:
            self._build_shell()
        self.navigate(current_view)

    def toggle_theme(self) -> None:
        """Toggle between light and dark themes."""
        updated = dict(self.config)
        updated["theme"] = "dark" if self.config.get("theme", "light") == "light" else "light"
        self.update_config(updated)

    def reset_sample_data(self) -> None:
        """Restore the built-in 12-student demo dataset."""
        self.students = create_sample_students()
        save_data(self.data_path, self.students, self.config)
        self.navigate(self._active_view_key)
        self.show_toast("Loaded 12 demo student records.", "success")

    def clear_all_students(self) -> None:
        """Remove all stored student records."""
        self.students = []
        save_data(self.data_path, self.students, self.config)
        self.navigate(self._active_view_key)
        self.show_toast("All student records cleared.", "warning")


def _enable_windows_dpi_awareness() -> None:
    """Improve text clarity on high-DPI Windows displays."""
    if sys.platform.startswith("win"):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


def main() -> None:
    """Launch the GradeWise desktop application."""
    _enable_windows_dpi_awareness()
    root = tk.Tk()
    GradeWiseApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
