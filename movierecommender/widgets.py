"""Reusable Tkinter widgets: movie cards, rating badges, search bar."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from PIL import Image, ImageTk

from . import theme
from .models import Movie
from .posters import DEFAULT_POSTER_SIZE, PosterLoader

CARD_WIDTH = 200


def badge_foreground(vote_average: float) -> str:
    return "#ffffff" if vote_average < 5.0 else "#121212"


class RatingBadge(ttk.Label):
    """A small coloured label showing a movie rating."""

    def __init__(self, parent: tk.Widget, vote_average: float, **kwargs) -> None:
        self.vote_average = vote_average
        super().__init__(
            parent,
            text=f"{vote_average:.1f}",
            font=theme.CARD_META_FONT,
            foreground=badge_foreground(vote_average),
            background=theme.rating_color(vote_average),
            padding=(6, 2),
            **kwargs,
        )


class SearchBar(ttk.Frame):
    """Search entry with a button; Enter triggers the search."""

    def __init__(
        self, parent: tk.Widget, on_search: Callable[[str], None], **kwargs
    ) -> None:
        super().__init__(parent, **kwargs)
        self._on_search = on_search
        self.entry_var = tk.StringVar()
        entry = ttk.Entry(self, textvariable=self.entry_var, width=32)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        entry.bind("<Return>", lambda _event: self._submit())
        self.entry = entry
        ttk.Button(self, text="Search", command=self._submit).pack(side="left")

    def _submit(self) -> None:
        self._on_search(self.entry_var.get().strip())

    @property
    def query(self) -> str:
        return self.entry_var.get().strip()


class MovieCard(tk.Frame):
    """One movie in the grid: poster, title, year and rating.

    Single click opens the detail dialog (via ``on_select``), double
    click opens the movie on TMDb (via ``on_open_tmdb``). The poster
    is loaded in the background and swapped in on the Tk thread.
    """

    def __init__(
        self,
        parent: tk.Widget,
        movie: Movie,
        poster_loader: PosterLoader,
        on_select: Callable[[Movie], None] | None = None,
        on_open_tmdb: Callable[[Movie], None] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(
            parent, bg=theme.CARD_BACKGROUND, highlightthickness=0, **kwargs
        )
        self.movie = movie
        self._on_select = on_select
        self._on_open_tmdb = on_open_tmdb
        self._photo: ImageTk.PhotoImage | None = None
        self._poster_loader = poster_loader

        self.poster_label = tk.Label(
            self, bg=theme.CARD_BACKGROUND, cursor="hand2", width=CARD_WIDTH
        )
        self.poster_label.pack(fill="x")
        self._set_placeholder()

        info = tk.Frame(self, bg=theme.CARD_BACKGROUND)
        info.pack(fill="x", padx=8, pady=(6, 10))

        title_text = movie.title
        if movie.year:
            title_text = f"{movie.title} ({movie.year})"
        title = tk.Label(
            info,
            text=title_text,
            font=theme.CARD_TITLE_FONT,
            bg=theme.CARD_BACKGROUND,
            fg=theme.TEXT,
            wraplength=180,
            justify="left",
            anchor="w",
        )
        title.pack(fill="x", anchor="w")

        meta = tk.Frame(info, bg=theme.CARD_BACKGROUND)
        meta.pack(fill="x", pady=(4, 0))
        RatingBadge(meta, movie.vote_average).pack(side="left")
        votes = tk.Label(
            meta,
            text=f"{movie.vote_count} votes",
            font=theme.CARD_META_FONT,
            bg=theme.CARD_BACKGROUND,
            fg=theme.MUTED_TEXT,
        )
        votes.pack(side="left", padx=(8, 0))

        for widget in (self, self.poster_label, info, title, meta, votes):
            widget.bind("<Enter>", self._on_hover)
            widget.bind("<Leave>", self._on_leave)
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Double-Button-1>", self._on_double_click)

        poster_loader.get_poster_async(
            movie.poster_path, self._on_poster_loaded, DEFAULT_POSTER_SIZE
        )

    def _set_placeholder(self) -> None:
        from .posters import make_placeholder

        image = make_placeholder(DEFAULT_POSTER_SIZE)
        self._photo = ImageTk.PhotoImage(image)
        self.poster_label.configure(image=self._photo)

    def _on_poster_loaded(self, image: Image.Image) -> None:
        # Called from a worker thread: hand the Tk update to the main loop.
        self.after(0, self._apply_poster, image)

    def _apply_poster(self, image: Image.Image) -> None:
        try:
            self._photo = ImageTk.PhotoImage(image)
            self.poster_label.configure(image=self._photo)
        except tk.TclError:
            pass

    def _on_hover(self, _event: tk.Event) -> None:
        self.configure(bg=theme.CARD_HOVER_BACKGROUND)

    def _on_leave(self, _event: tk.Event) -> None:
        self.configure(bg=theme.CARD_BACKGROUND)

    def _on_click(self, _event: tk.Event) -> None:
        if self._on_select is not None:
            self._on_select(self.movie)

    def _on_double_click(self, _event: tk.Event) -> None:
        if self._on_open_tmdb is not None:
            self._on_open_tmdb(self.movie)
