"""Color palettes, font helpers, and ttk theme configuration."""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk

LIGHT_PALETTE: dict[str, str] = {
    "name": "light",
    "app_bg": "#F3F6FB",
    "sidebar_bg": "#1B3664",
    "sidebar_header_bg": "#152B52",
    "sidebar_hover": "#244780",
    "sidebar_active": "#2D5BA6",
    "sidebar_text": "#CBD5E1",
    "sidebar_text_active": "#FFFFFF",
    "topbar_bg": "#FFFFFF",
    "card_bg": "#FFFFFF",
    "card_alt_bg": "#F8FAFC",
    "card_border": "#E2E8F0",
    "alert_bg": "#FEF2F2",
    "alert_border": "#FECACA",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#64748B",
    "accent_blue": "#2563EB",
    "accent_blue_hover": "#1D4ED8",
    "accent_blue_soft": "#DBEAFE",
    "accent_purple": "#7C3AED",
    "accent_purple_hover": "#6D28D9",
    "accent_purple_soft": "#EDE9FE",
    "accent_green": "#059669",
    "accent_green_hover": "#047857",
    "accent_green_soft": "#D1FAE5",
    "accent_amber": "#D97706",
    "accent_amber_hover": "#B45309",
    "accent_amber_soft": "#FEF3C7",
    "accent_pink": "#DB2777",
    "accent_pink_hover": "#BE185D",
    "accent_pink_soft": "#FCE7F3",
    "accent_red": "#DC2626",
    "accent_red_hover": "#B91C1C",
    "accent_red_soft": "#FEE2E2",
    "accent_teal": "#0D9488",
    "accent_teal_hover": "#0F766E",
    "accent_teal_soft": "#CCFBF1",
    "input_bg": "#FFFFFF",
    "input_border": "#CBD5E1",
    "track_bg": "#E2E8F0",
    "table_alt": "#F8FAFC",
    "table_select": "#DBEAFE",
    "table_header_bg": "#F1F5F9",
}

DARK_PALETTE: dict[str, str] = {
    "name": "dark",
    "app_bg": "#0B0F19",
    "sidebar_bg": "#111827",
    "sidebar_header_bg": "#172544",
    "sidebar_hover": "#1E293B",
    "sidebar_active": "#2563EB",
    "sidebar_text": "#9CA3AF",
    "sidebar_text_active": "#FFFFFF",
    "topbar_bg": "#111827",
    "card_bg": "#161E2E",
    "card_alt_bg": "#1E293B",
    "card_border": "#263248",
    "alert_bg": "#2B161B",
    "alert_border": "#7F1D1D",
    "text_primary": "#F8FAFC",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    "accent_blue": "#3B82F6",
    "accent_blue_hover": "#2563EB",
    "accent_blue_soft": "#1E3A5F",
    "accent_purple": "#8B5CF6",
    "accent_purple_hover": "#7C3AED",
    "accent_purple_soft": "#2E1F5E",
    "accent_green": "#10B981",
    "accent_green_hover": "#059669",
    "accent_green_soft": "#0D3B2E",
    "accent_amber": "#F59E0B",
    "accent_amber_hover": "#D97706",
    "accent_amber_soft": "#452B08",
    "accent_pink": "#EC4899",
    "accent_pink_hover": "#DB2777",
    "accent_pink_soft": "#4C1634",
    "accent_red": "#EF4444",
    "accent_red_hover": "#DC2626",
    "accent_red_soft": "#451417",
    "accent_teal": "#14B8A6",
    "accent_teal_hover": "#0D9488",
    "accent_teal_soft": "#0D3B38",
    "input_bg": "#0F172A",
    "input_border": "#334155",
    "track_bg": "#263248",
    "table_alt": "#1B2436",
    "table_select": "#1E3A5F",
    "table_header_bg": "#1E293B",
}


def get_palette(theme_name: str) -> dict[str, str]:
    """Return the theme palette dictionary for 'light' or 'dark'."""
    return DARK_PALETTE if str(theme_name).lower() == "dark" else LIGHT_PALETTE


def get_font_family() -> str:
    """Choose a clean native UI font for the current operating system."""
    if sys.platform.startswith("win"):
        return "Segoe UI"
    if sys.platform == "darwin":
        return "SF Pro Text"
    return "Helvetica"


def get_mono_font_family() -> str:
    """Choose a clean monospace font for tabular reports."""
    if sys.platform.startswith("win"):
        return "Consolas"
    if sys.platform == "darwin":
        return "Menlo"
    return "Courier"


def font_tuple(size: int, weight: str = "normal") -> tuple[str, int, str]:
    """Return a Tkinter font tuple."""
    return (get_font_family(), size, weight)


def configure_ttk_styles(root: tk.Misc, palette: dict[str, str]) -> None:
    """Apply consistent theme styling to ttk Treeview, Combobox, and Scrollbar."""
    style = ttk.Style(root)
    style.theme_use("clam")

    family = get_font_family()
    style.configure(
        "App.Treeview",
        background=palette["card_bg"],
        foreground=palette["text_primary"],
        fieldbackground=palette["card_bg"],
        borderwidth=0,
        rowheight=32,
        font=(family, 10),
    )
    style.map(
        "App.Treeview",
        background=[("selected", palette["table_select"])],
        foreground=[("selected", palette["text_primary"])],
    )
    style.configure(
        "App.Treeview.Heading",
        background=palette["table_header_bg"],
        foreground=palette["text_secondary"],
        relief="flat",
        borderwidth=0,
        font=(family, 10, "bold"),
        padding=(8, 8),
    )
    style.map(
        "App.Treeview.Heading",
        background=[("active", palette["card_border"])],
    )

    style.configure(
        "App.TCombobox",
        fieldbackground=palette["input_bg"],
        background=palette["card_alt_bg"],
        foreground=palette["text_primary"],
        bordercolor=palette["input_border"],
        arrowcolor=palette["text_secondary"],
        padding=(8, 5),
        font=(family, 10),
    )
    style.map(
        "App.TCombobox",
        fieldbackground=[("readonly", palette["input_bg"])],
        foreground=[("readonly", palette["text_primary"])],
        selectbackground=[("readonly", palette["input_bg"])],
        selectforeground=[("readonly", palette["text_primary"])],
    )

    style.configure(
        "App.Vertical.TScrollbar",
        background=palette["card_border"],
        troughcolor=palette["app_bg"],
        borderwidth=0,
        arrowsize=12,
    )
