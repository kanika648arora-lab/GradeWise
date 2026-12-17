"""Reusable custom Tkinter and Canvas UI components."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, Callable

from theme import font_tuple


def draw_rounded_rect(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    radius: float = 10,
    **kwargs: Any,
) -> int:
    """Draw a crisp rounded rectangle using anchored smooth polygon points."""
    width = max(1.0, x2 - x1)
    height = max(1.0, y2 - y1)
    r = max(0.0, min(radius, width / 2.0, height / 2.0))

    points = [
        x1 + r, y1,
        x1 + r, y1,
        x2 - r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class RoundedButton(tk.Canvas):
    """Canvas-backed rounded button with smooth hover and click handling."""

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        command: Callable[[], None] | None = None,
        bg_color: str = "#2563EB",
        hover_color: str = "#1D4ED8",
        fg_color: str = "#FFFFFF",
        outline_color: str = "",
        parent_bg: str = "#FFFFFF",
        height: int = 38,
        width: int | None = None,
        radius: int = 10,
        font_size: int = 10,
        font_weight: str = "bold",
    ) -> None:
        init_width = width if width is not None else max(110, len(text) * 9 + 34)
        super().__init__(
            parent,
            width=init_width,
            height=height,
            bg=parent_bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._text = text
        self._command = command
        self._bg_color = bg_color
        self._hover_color = hover_color
        self._fg_color = fg_color
        self._outline_color = outline_color
        self._radius = radius
        self._font = font_tuple(font_size, font_weight)
        self._hovered = False
        self._disabled = False

        self.bind("<Configure>", self._redraw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def configure_colors(
        self,
        bg_color: str | None = None,
        hover_color: str | None = None,
        fg_color: str | None = None,
        parent_bg: str | None = None,
    ) -> None:
        """Update button colors dynamically."""
        if bg_color is not None:
            self._bg_color = bg_color
        if hover_color is not None:
            self._hover_color = hover_color
        if fg_color is not None:
            self._fg_color = fg_color
        if parent_bg is not None:
            self.configure(bg=parent_bg)
        self._redraw()

    def set_text(self, text: str) -> None:
        """Update the button label."""
        self._text = text
        self._redraw()

    def set_disabled(self, disabled: bool) -> None:
        """Enable or disable click interaction."""
        self._disabled = disabled
        self.configure(cursor="" if disabled else "hand2")
        self._redraw()

    def _on_enter(self, _event: tk.Event) -> None:
        if not self._disabled:
            self._hovered = True
            self._redraw()

    def _on_leave(self, _event: tk.Event) -> None:
        self._hovered = False
        self._redraw()

    def _on_click(self, _event: tk.Event) -> None:
        if not self._disabled and self._command is not None:
            self._command()

    def _redraw(self, _event: tk.Event | None = None) -> None:
        self.delete("all")
        w = max(self.winfo_width(), 40)
        h = max(self.winfo_height(), 24)
        fill = self._hover_color if (self._hovered and not self._disabled) else self._bg_color
        outline = self._outline_color if self._outline_color else fill
        draw_rounded_rect(
            self,
            1,
            1,
            w - 2,
            h - 2,
            radius=self._radius,
            fill=fill,
            outline=outline,
            width=1,
        )
        self.create_text(
            w / 2.0,
            h / 2.0,
            text=self._text,
            fill=self._fg_color,
            font=self._font,
        )


class IconBadge(tk.Canvas):
    """Rounded-square vector icon badge used inside KPI cards."""

    def __init__(
        self,
        parent: tk.Misc,
        icon_kind: str,
        bg_color: str,
        fg_color: str,
        parent_bg: str,
        size: int = 44,
    ) -> None:
        super().__init__(
            parent,
            width=size,
            height=size,
            bg=parent_bg,
            highlightthickness=0,
            bd=0,
        )
        draw_rounded_rect(self, 1, 1, size - 2, size - 2, radius=11, fill=bg_color, outline="")
        self._draw_icon(icon_kind, fg_color, size)

    def _draw_icon(self, kind: str, color: str, s: int) -> None:
        cx = s / 2.0
        cy = s / 2.0

        if kind == "students":
            # Two clean stylized silhouettes
            self.create_oval(cx - 8, cy - 9, cx - 1, cy - 2, outline=color, width=2)
            self.create_arc(cx - 12, cy + 1, cx + 3, cy + 12, start=0, extent=180, style="arc", outline=color, width=2)
            self.create_oval(cx + 2, cy - 8, cx + 8, cy - 2, outline=color, width=1.8)
            self.create_arc(cx, cy + 2, cx + 11, cy + 11, start=0, extent=180, style="arc", outline=color, width=1.8)
        elif kind == "average":
            # Rising bar / chart symbol
            self.create_rectangle(cx - 10, cy + 1, cx - 5, cy + 9, fill=color, outline="")
            self.create_rectangle(cx - 2.5, cy - 4, cx + 2.5, cy + 9, fill=color, outline="")
            self.create_rectangle(cx + 5, cy - 9, cx + 10, cy + 9, fill=color, outline="")
        elif kind == "pass":
            # Circle + checkmark
            self.create_oval(cx - 10, cy - 10, cx + 10, cy + 10, outline=color, width=2)
            self.create_line(cx - 5, cy, cx - 1, cy + 4, cx + 6, cy - 4, fill=color, width=2.2, capstyle="round", joinstyle="round")
        elif kind == "trophy":
            # Clean trophy cup
            self.create_line(cx - 7, cy - 8, cx + 7, cy - 8, cx + 5, cy + 1, cx - 5, cy + 1, cx - 7, cy - 8, fill=color, width=2, joinstyle="round")
            self.create_line(cx, cy + 1, cx, cy + 7, fill=color, width=2)
            self.create_line(cx - 5, cy + 8, cx + 5, cy + 8, fill=color, width=2.2, capstyle="round")
        elif kind == "alert":
            # Warning triangle
            self.create_polygon(cx, cy - 9, cx + 10, cy + 8, cx - 10, cy + 8, outline=color, fill="", width=2, joinstyle="round")
            self.create_line(cx, cy - 3, cx, cy + 2, fill=color, width=2, capstyle="round")
            self.create_oval(cx - 1, cy + 4.5, cx + 1, cy + 6.5, fill=color, outline="")
        else:
            # Graduation cap
            self.create_polygon(cx, cy - 8, cx + 11, cy - 2, cx, cy + 4, cx - 11, cy - 2, outline=color, fill="", width=2)
            self.create_arc(cx - 6, cy + 1, cx + 6, cy + 9, start=180, extent=180, style="arc", outline=color, width=2)


class Card(tk.Frame):
    """Bordered modern card container with optional header and body frame."""

    def __init__(
        self,
        parent: tk.Misc,
        palette: dict[str, str],
        title: str = "",
        subtitle: str = "",
        bg_override: str | None = None,
        border_override: str | None = None,
        padx: int = 18,
        pady: int = 16,
    ) -> None:
        bg = bg_override or palette["card_bg"]
        border = border_override or palette["card_border"]
        super().__init__(
            parent,
            bg=bg,
            highlightbackground=border,
            highlightthickness=1,
            bd=0,
        )
        self.palette = palette
        self.bg_color = bg

        self.header_right: tk.Frame | None = None
        if title:
            header = tk.Frame(self, bg=bg)
            header.pack(fill="x", padx=padx, pady=(pady, 6))

            title_col = tk.Frame(header, bg=bg)
            title_col.pack(side="left", fill="x", expand=True)

            tk.Label(
                title_col,
                text=title,
                bg=bg,
                fg=palette["text_primary"],
                font=font_tuple(12, "bold"),
                anchor="w",
            ).pack(anchor="w")

            if subtitle:
                tk.Label(
                    title_col,
                    text=subtitle,
                    bg=bg,
                    fg=palette["text_muted"],
                    font=font_tuple(9),
                    anchor="w",
                ).pack(anchor="w", pady=(2, 0))

            self.header_right = tk.Frame(header, bg=bg)
            self.header_right.pack(side="right", anchor="ne")

        self.body = tk.Frame(self, bg=bg)
        top_pad = 4 if title else pady
        self.body.pack(fill="both", expand=True, padx=padx, pady=(top_pad, pady))


class StatCard(tk.Frame):
    """Dashboard KPI card with figure, icon badge, subtitle, and bottom accent strip."""

    def __init__(
        self,
        parent: tk.Misc,
        palette: dict[str, str],
        title: str,
        value: str,
        subtitle: str,
        accent_color: str,
        soft_bg: str,
        icon_kind: str,
    ) -> None:
        card_bg = palette["card_bg"]
        super().__init__(
            parent,
            bg=card_bg,
            highlightbackground=palette["card_border"],
            highlightthickness=1,
            bd=0,
        )
        inner = tk.Frame(self, bg=card_bg)
        inner.pack(fill="both", expand=True, padx=16, pady=(14, 12))

        top_row = tk.Frame(inner, bg=card_bg)
        top_row.pack(fill="x")

        left_col = tk.Frame(top_row, bg=card_bg)
        left_col.pack(side="left", fill="x", expand=True)

        tk.Label(
            left_col,
            text=title,
            bg=card_bg,
            fg=palette["text_muted"],
            font=font_tuple(9, "bold"),
            anchor="w",
        ).pack(anchor="w")

        self.value_lbl = tk.Label(
            left_col,
            text=value,
            bg=card_bg,
            fg=palette["text_primary"],
            font=font_tuple(20, "bold"),
            anchor="w",
        )
        self.value_lbl.pack(anchor="w", pady=(4, 2))

        self.sub_lbl = tk.Label(
            left_col,
            text=subtitle,
            bg=card_bg,
            fg=palette["text_secondary"],
            font=font_tuple(9),
            anchor="w",
        )
        self.sub_lbl.pack(anchor="w")

        IconBadge(
            top_row,
            icon_kind=icon_kind,
            bg_color=soft_bg,
            fg_color=accent_color,
            parent_bg=card_bg,
            size=44,
        ).pack(side="right", anchor="n", padx=(8, 0))

        # Subtle bottom accent bar
        tk.Frame(self, bg=accent_color, height=3).pack(fill="x", side="bottom")


class ProgressBarCanvas(tk.Canvas):
    """Responsive rounded horizontal progress bar."""

    def __init__(
        self,
        parent: tk.Misc,
        percentage: float,
        fill_color: str,
        track_color: str,
        parent_bg: str,
        height: int = 10,
    ) -> None:
        super().__init__(
            parent,
            height=height,
            bg=parent_bg,
            highlightthickness=0,
            bd=0,
        )
        self._pct = max(0.0, min(100.0, float(percentage)))
        self._fill_color = fill_color
        self._track_color = track_color
        self._height = height
        self.bind("<Configure>", self._redraw)

    def set_progress(self, percentage: float, fill_color: str | None = None) -> None:
        """Update progress value and trigger redraw."""
        self._pct = max(0.0, min(100.0, float(percentage)))
        if fill_color is not None:
            self._fill_color = fill_color
        self._redraw()

    def _redraw(self, _event: tk.Event | None = None) -> None:
        self.delete("all")
        w = max(self.winfo_width(), 20)
        h = self._height
        r = h / 2.0
        draw_rounded_rect(self, 0, 0, w, h, radius=r, fill=self._track_color, outline="")
        if self._pct > 0:
            fill_w = max(h, (w * self._pct) / 100.0)
            draw_rounded_rect(self, 0, 0, min(w, fill_w), h, radius=r, fill=self._fill_color, outline="")


class BarChartCanvas(tk.Canvas):
    """Responsive bar chart on Tkinter Canvas (single series or comparison pairs)."""

    def __init__(
        self,
        parent: tk.Misc,
        palette: dict[str, str],
        height: int = 230,
    ) -> None:
        super().__init__(
            parent,
            height=height,
            bg=palette["card_bg"],
            highlightthickness=0,
            bd=0,
        )
        self.palette = palette
        self._items: list[dict[str, Any]] = []
        self._max_y: float = 100.0
        self._threshold_y: float | None = None
        self._threshold_label: str = ""
        self._suffix: str = ""
        self.bind("<Configure>", self._redraw)

    def set_data(
        self,
        items: list[dict[str, Any]],
        max_y: float = 100.0,
        threshold_y: float | None = None,
        threshold_label: str = "",
        suffix: str = "",
    ) -> None:
        """Provide bar chart series.

        Each item dict supports:
          label: str
          value: float
          color: str
          compare_value: float | None (optional second bar)
          compare_color: str (optional)
        """
        self._items = items
        self._max_y = max(1.0, float(max_y))
        self._threshold_y = threshold_y
        self._threshold_label = threshold_label
        self._suffix = suffix
        self._redraw()

    def _redraw(self, _event: tk.Event | None = None) -> None:
        self.delete("all")
        w = max(self.winfo_width(), 240)
        h = max(self.winfo_height(), 160)

        if not self._items:
            self.create_text(
                w / 2.0,
                h / 2.0,
                text="No chart data available",
                fill=self.palette["text_muted"],
                font=font_tuple(10),
            )
            return

        pad_left = 42
        pad_right = 18
        pad_top = 24
        pad_bottom = 38
        plot_w = max(40.0, w - pad_left - pad_right)
        plot_h = max(40.0, h - pad_top - pad_bottom)

        # Horizontal gridlines (4 steps)
        steps = 4
        for step in range(steps + 1):
            frac = step / steps
            y_val = self._max_y * frac
            y = pad_top + plot_h - (frac * plot_h)
            self.create_line(
                pad_left,
                y,
                w - pad_right,
                y,
                fill=self.palette["card_border"],
                dash=(2, 3) if step > 0 else (),
            )
            label_txt = f"{int(round(y_val))}{self._suffix}" if self._max_y >= 5 else f"{y_val:.1f}"
            self.create_text(
                pad_left - 8,
                y,
                text=label_txt,
                fill=self.palette["text_muted"],
                font=font_tuple(8),
                anchor="e",
            )

        # Optional passing threshold line
        if self._threshold_y is not None and 0 <= self._threshold_y <= self._max_y:
            ty = pad_top + plot_h - ((self._threshold_y / self._max_y) * plot_h)
            self.create_line(
                pad_left,
                ty,
                w - pad_right,
                ty,
                fill=self.palette["accent_red"],
                dash=(5, 4),
                width=1.5,
            )
            if self._threshold_label:
                self.create_text(
                    w - pad_right - 2,
                    ty - 8,
                    text=self._threshold_label,
                    fill=self.palette["accent_red"],
                    font=font_tuple(8, "bold"),
                    anchor="e",
                )

        n = len(self._items)
        group_w = plot_w / n
        has_compare = any(item.get("compare_value") is not None for item in self._items)

        for idx, item in enumerate(self._items):
            cx = pad_left + idx * group_w + group_w / 2.0
            val = max(0.0, min(self._max_y, float(item.get("value", 0.0))))
            bar_h = (val / self._max_y) * plot_h
            color = item.get("color", self.palette["accent_blue"])

            if has_compare and item.get("compare_value") is not None:
                bw = min(26.0, group_w * 0.30)
                gap = 4.0
                x1 = cx - bw - gap / 2.0
                x2 = x1 + bw
                y1 = pad_top + plot_h - bar_h
                y2 = pad_top + plot_h
                if bar_h > 2:
                    draw_rounded_rect(self, x1, y1, x2, y2, radius=4, fill=color, outline="")
                self.create_text(
                    (x1 + x2) / 2.0,
                    y1 - 8,
                    text=f"{val:g}",
                    fill=self.palette["text_primary"],
                    font=font_tuple(8, "bold"),
                )

                c_val = max(0.0, min(self._max_y, float(item["compare_value"])))
                c_h = (c_val / self._max_y) * plot_h
                cx1 = cx + gap / 2.0
                cx2 = cx1 + bw
                cy1 = pad_top + plot_h - c_h
                c_color = item.get("compare_color", self.palette["track_bg"])
                if c_h > 2:
                    draw_rounded_rect(self, cx1, cy1, cx2, y2, radius=4, fill=c_color, outline="")
                self.create_text(
                    (cx1 + cx2) / 2.0,
                    cy1 - 8,
                    text=f"{c_val:g}",
                    fill=self.palette["text_muted"],
                    font=font_tuple(8),
                )
            else:
                bw = min(44.0, group_w * 0.52)
                x1 = cx - bw / 2.0
                x2 = cx + bw / 2.0
                y1 = pad_top + plot_h - bar_h
                y2 = pad_top + plot_h
                if bar_h > 2:
                    draw_rounded_rect(self, x1, y1, x2, y2, radius=5, fill=color, outline="")
                self.create_text(
                    cx,
                    y1 - 9,
                    text=f"{val:g}{self._suffix}",
                    fill=self.palette["text_primary"],
                    font=font_tuple(9, "bold"),
                )

            label = str(item.get("label", ""))
            short_label = label if len(label) <= 13 else label[:11] + ".."
            self.create_text(
                cx,
                pad_top + plot_h + 15,
                text=short_label,
                fill=self.palette["text_secondary"],
                font=font_tuple(9),
            )


class ScrollableFrame(tk.Frame):
    """Vertically scrollable frame that stretches content cleanly to full width."""

    def __init__(self, parent: tk.Misc, bg: str) -> None:
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(
            self,
            orient="vertical",
            command=self.canvas.yview,
            style="App.Vertical.TScrollbar",
        )
        self.content = tk.Frame(self.canvas, bg=bg)

        self._window_id = self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.content.bind("<Configure>", self._on_content_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _on_content_configure(self, _event: tk.Event) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event: tk.Event) -> None:
        self.canvas.itemconfigure(self._window_id, width=event.width)

    def _bind_mousewheel(self, _event: tk.Event) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event: tk.Event) -> None:
        self.canvas.unbind_all("<MouseWheel>")

    def _on_mousewheel(self, event: tk.Event) -> None:
        # Avoid hijacking scroll if hovering inside a Treeview or multiline Text
        widget = event.widget
        while widget is not None:
            cls_name = widget.winfo_class()
            if cls_name in ("Treeview", "Text", "Listbox"):
                return
            widget = getattr(widget, "master", None)
        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def scroll_to_top(self) -> None:
        """Reset scroll position to top."""
        self.canvas.yview_moveto(0.0)
