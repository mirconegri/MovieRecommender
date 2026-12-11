"""Dark theme: the single source of truth for colours and fonts."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

BACKGROUND = "#121212"
CARD_BACKGROUND = "#1e1e1e"
CARD_HOVER_BACKGROUND = "#2a2a2a"
SURFACE = "#1e1e1e"
BORDER = "#333333"
TEXT = "#ffffff"
MUTED_TEXT = "#9e9e9e"
ACCENT = "#E50914"  # Netflix red
ACCENT_HOVER = "#f6121d"
SUCCESS = "#46d369"
WARNING = "#d2a24c"
DANGER = "#e50914"

FONT_FAMILY = "Segoe UI"
TITLE_FONT = (FONT_FAMILY, 20, "bold")
SUBTITLE_FONT = (FONT_FAMILY, 11)
BODY_FONT = (FONT_FAMILY, 11)
SMALL_FONT = (FONT_FAMILY, 10)
CARD_TITLE_FONT = (FONT_FAMILY, 10, "bold")
CARD_META_FONT = (FONT_FAMILY, 9)
BUTTON_FONT = (FONT_FAMILY, 11, "bold")

PAD = 10
CARD_WIDTH = 200
CARD_IMAGE_HEIGHT = 300


def rating_color(vote_average: float) -> str:
    """Badge colour for a rating: green for good, amber for mixed, red for low."""
    if vote_average >= 7.0:
        return SUCCESS
    if vote_average >= 5.0:
        return WARNING
    return DANGER


def apply_theme(root: tk.Tk) -> ttk.Style:
    """Apply the dark theme to a Tk root window and return its style."""
    root.configure(bg=BACKGROUND)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure("TFrame", background=BACKGROUND)
    style.configure("Card.TFrame", background=CARD_BACKGROUND)
    style.configure("TLabel", background=BACKGROUND, foreground=TEXT, font=BODY_FONT)
    style.configure("Title.TLabel", font=TITLE_FONT, foreground=TEXT)
    style.configure("Muted.TLabel", foreground=MUTED_TEXT, font=SMALL_FONT)
    style.configure("Card.TLabel", background=CARD_BACKGROUND, foreground=TEXT)
    style.configure(
        "TButton",
        background=ACCENT,
        foreground=TEXT,
        font=BUTTON_FONT,
        borderwidth=0,
        padding=(12, 8),
    )
    style.map("TButton", background=[("active", ACCENT_HOVER), ("pressed", ACCENT)])
    style.configure(
        "Secondary.TButton",
        background=SURFACE,
        foreground=TEXT,
        font=BODY_FONT,
        padding=(10, 6),
    )
    style.map("Secondary.TButton", background=[("active", CARD_HOVER_BACKGROUND)])
    style.configure(
        "TCombobox",
        fieldbackground=SURFACE,
        background=SURFACE,
        foreground=TEXT,
        arrowcolor=TEXT,
        font=BODY_FONT,
    )
    # Keep the text readable when the combobox is readonly: some
    # platforms otherwise render white text on a white field.
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", SURFACE)],
        foreground=[("readonly", TEXT)],
        background=[("readonly", SURFACE)],
    )
    style.configure("TEntry", fieldbackground=SURFACE, foreground=TEXT, font=BODY_FONT)
    style.configure(
        "TSpinbox", fieldbackground=SURFACE, foreground=TEXT, font=BODY_FONT
    )
    style.configure("TProgressbar", background=ACCENT, troughcolor=SURFACE)
    style.configure("TNotebook", background=BACKGROUND, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background=SURFACE,
        foreground=TEXT,
        font=BODY_FONT,
        padding=(12, 6),
    )
    style.map("TNotebook.Tab", background=[("selected", CARD_HOVER_BACKGROUND)])
    style.configure("Vertical.TScrollbar", background=SURFACE, troughcolor=BACKGROUND)
    return style
