"""Main application window.

Header (title and search), controls (genre, sort, minimum votes),
mode selector (Discover, Search, Trending, Favorites), a responsive
scrollable poster grid, and a status bar. Network work runs on
background threads; results are applied on the Tk main thread.

The app starts without an API key: it shows an empty state explaining
how to get one instead of exiting. Favorites work without a key.
"""

from __future__ import annotations

import threading
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk
from typing import Callable

from . import theme
from .config import (
    DEFAULT_MIN_VOTES,
    SORT_OPTIONS,
    TMDB_API_SETTINGS_URL,
    get_api_key,
    save_api_key,
)
from .favorites import FavoritesStore
from .models import Movie
from .posters import PosterLoader
from .tmdb import TMDbClient, TmdbError
from .widgets import MovieCard, SearchBar

MODES = ("Discover", "Search", "Trending", "Favorites")


class MovieRecommenderApp(tk.Tk):
    """Tk root window for the movie recommender."""

    def __init__(
        self,
        client: TMDbClient | None = None,
        favorites_store: FavoritesStore | None = None,
        poster_loader: PosterLoader | None = None,
    ) -> None:
        super().__init__()
        self.title("Movie Recommender")
        self.geometry("1100x850")
        self.minsize(700, 500)
        theme.apply_theme(self)

        api_key = get_api_key()
        self.client = client
        if self.client is None and api_key:
            try:
                self.client = TMDbClient(api_key)
            except TmdbError:
                self.client = None
        self.favorites = favorites_store or FavoritesStore()
        self.poster_loader = poster_loader or PosterLoader()

        self.genres: dict[str, int] = {}
        self.genre_names: list[str] = []
        self.mode = "Discover"
        self.current_genre_id: int | None = None
        self.current_query = ""
        self.current_page = 1
        self.current_sort = "Top rated"
        self.movies: list[Movie] = []
        self.cards: list[MovieCard] = []
        self._loading = False

        self._build_header()
        self._build_controls()
        self._build_grid()
        self._build_status_bar()

        if self.client is not None:
            self._load_genres_in_background()
        else:
            self._show_no_key_state()

    # -- layout ---------------------------------------------------------

    def _build_header(self) -> None:
        header = ttk.Frame(self)
        header.pack(fill="x", padx=theme.PAD, pady=(theme.PAD, 0))

        title = ttk.Label(header, text="Movie Recommender", style="Title.TLabel")
        title.pack(side="left", anchor="w")
        subtitle = ttk.Label(
            header,
            text="Top-rated movies from TMDb",
            style="Muted.TLabel",
        )
        subtitle.pack(side="left", anchor="s", padx=(10, 0), pady=(0, 4))

        self.search_bar = SearchBar(header, on_search=self._on_search)
        self.search_bar.pack(side="right", anchor="e")

    def _build_controls(self) -> None:
        controls = ttk.Frame(self)
        controls.pack(fill="x", padx=theme.PAD, pady=theme.PAD)

        ttk.Label(controls, text="Genre:").pack(side="left")
        self.genre_var = tk.StringVar()
        self.genre_combo = ttk.Combobox(
            controls, textvariable=self.genre_var, state="readonly", width=20
        )
        self.genre_combo.pack(side="left", padx=(6, 16))

        ttk.Label(controls, text="Sort by:").pack(side="left")
        self.sort_var = tk.StringVar(value=self.current_sort)
        sort_combo = ttk.Combobox(
            controls,
            textvariable=self.sort_var,
            values=list(SORT_OPTIONS),
            state="readonly",
            width=14,
        )
        sort_combo.pack(side="left", padx=(6, 16))
        sort_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_recommend())

        ttk.Label(controls, text="Min. votes:").pack(side="left")
        self.min_votes_var = tk.IntVar(value=DEFAULT_MIN_VOTES)
        min_votes = ttk.Spinbox(
            controls,
            from_=0,
            to=10000,
            increment=50,
            textvariable=self.min_votes_var,
            width=7,
        )
        min_votes.pack(side="left", padx=(6, 16))

        ttk.Button(
            controls, text="Recommend Movies", command=self._on_recommend
        ).pack(side="left")
        ttk.Button(
            controls,
            text="Change API key",
            style="Secondary.TButton",
            command=self._show_no_key_state,
        ).pack(side="left", padx=(8, 0))

        modes = ttk.Frame(self)
        modes.pack(fill="x", padx=theme.PAD, pady=(0, theme.PAD))
        self.mode_var = tk.StringVar(value=self.mode)
        for mode in MODES:
            ttk.Button(
                modes,
                text=mode,
                style="Secondary.TButton",
                command=lambda m=mode: self._set_mode(m),
            ).pack(side="left", padx=(0, 6))

    def _build_grid(self) -> None:
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True, padx=theme.PAD)

        self.canvas = tk.Canvas(
            container, bg=theme.BACKGROUND, highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            container, orient="vertical", command=self.canvas.yview
        )
        self.scroll_frame = tk.Frame(self.canvas, bg=theme.BACKGROUND)
        self.scroll_frame.bind(
            "<Configure>",
            lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.create_window(
            (0, 0), window=self.scroll_frame, anchor="nw", tags="frame_window"
        )
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfig("frame_window", width=event.width),
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.canvas.bind("<Configure>", self._on_resize, add="+")
        self.canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)

        self.load_more_button = tk.Button(
            self.scroll_frame,
            text="Load more movies",
            bg=theme.ACCENT,
            fg=theme.TEXT,
            font=theme.BUTTON_FONT,
            relief="flat",
            padx=12,
            pady=8,
            command=self._load_more,
        )

    def _build_status_bar(self) -> None:
        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=theme.PAD, pady=(4, theme.PAD))
        self.status_var = tk.StringVar(value="Ready.")
        ttk.Label(bar, textvariable=self.status_var, style="Muted.TLabel").pack(
            side="left"
        )
        self.progress = ttk.Progressbar(bar, mode="indeterminate", length=120)
        self.progress.pack(side="right")

    # -- data loading ---------------------------------------------------

    def _load_genres_in_background(self) -> None:
        def work() -> None:
            try:
                genres = self.client.get_genres() if self.client else {}
            except TmdbError as exc:
                self.after(0, self._set_status, f"Could not load genres: {exc}")
                return
            self.after(0, self._apply_genres, genres)

        threading.Thread(target=work, daemon=True).start()

    def _apply_genres(self, genres: dict[str, int]) -> None:
        self.genres = genres
        self.genre_names = sorted(genres)
        self.genre_combo.configure(values=self.genre_names)
        if self.genre_names and not self.genre_var.get():
            self.genre_var.set(self.genre_names[0])

    def _require_client(self) -> bool:
        if self.client is None:
            self._show_no_key_state()
            return False
        return True

    def _fetch_async(self, fetch: Callable[[], list[Movie]]) -> None:
        """Run ``fetch`` on a worker thread and display its results."""
        if self._loading:
            return
        self._set_loading(True)

        def work() -> None:
            try:
                movies = fetch()
            except TmdbError as exc:
                self.after(0, self._fetch_failed, str(exc))
                return
            self.after(0, self._fetch_done, movies)

        threading.Thread(target=work, daemon=True).start()

    def _fetch_done(self, movies: list[Movie]) -> None:
        self._set_loading(False)
        self._display_movies(movies, append=self.current_page > 1)

    def _fetch_failed(self, message: str) -> None:
        self._set_loading(False)
        self._set_status(f"Error: {message}")
        messagebox.showerror("Error", message)

    # -- modes ----------------------------------------------------------

    def _set_mode(self, mode: str) -> None:
        self.mode = mode
        self.mode_var.set(mode)
        self.current_page = 1
        if mode == "Trending":
            self._show_trending()
        elif mode == "Favorites":
            self._show_favorites()
        elif mode == "Search":
            self._on_search(self.search_bar.query)
        else:
            self._on_recommend()

    def _on_recommend(self) -> None:
        self.mode = "Discover"
        self.mode_var.set("Discover")
        if not self._require_client():
            return
        genre_name = self.genre_var.get()
        if not genre_name:
            messagebox.showwarning("Warning", "Please select a genre first.")
            return
        self.current_genre_id = self.genres.get(genre_name)
        if self.current_genre_id is None:
            self._set_status("Genres are still loading. Please try again.")
            return
        self.current_sort = self.sort_var.get()
        self.current_page = 1
        sort_by = SORT_OPTIONS.get(self.current_sort, "vote_average.desc")
        try:
            min_votes = int(self.min_votes_var.get())
        except (tk.TclError, ValueError):
            min_votes = DEFAULT_MIN_VOTES
        genre_id = self.current_genre_id
        self._set_status(f"Loading top movies for {genre_name}...")
        self._fetch_async(
            lambda: self.client.discover_by_genre(  # type: ignore[union-attr]
                genre_id, page=self.current_page, sort_by=sort_by, min_votes=min_votes
            )
        )

    def _on_search(self, query: str) -> None:
        self.mode = "Search"
        self.mode_var.set("Search")
        if not query:
            self._set_status("Type a title in the search box first.")
            return
        if not self._require_client():
            return
        self.current_query = query
        self.current_page = 1
        self._set_status(f"Searching for {query!r}...")
        self._fetch_async(
            lambda: self.client.search(query, page=self.current_page)  # type: ignore[union-attr]
        )

    def _show_trending(self) -> None:
        if not self._require_client():
            return
        self.current_page = 1
        self._set_status("Loading trending movies...")
        self._fetch_async(
            lambda: self.client.trending(page=self.current_page)  # type: ignore[union-attr]
        )

    def _show_favorites(self) -> None:
        movies = self.favorites.load()
        self.current_page = 1
        if not movies:
            self._clear_grid()
            self._show_empty("No favorites yet. Open a movie and add it to favorites.")
            self._set_status("No favorites yet.")
            return
        self._display_movies(movies, append=False)
        self._set_status(f"{len(movies)} favorite(s).")

    def _load_more(self) -> None:
        if self.mode == "Favorites" or self._loading:
            return
        if not self._require_client():
            return
        self.current_page += 1
        if self.mode == "Search":
            query = self.current_query
            self._fetch_async(
                lambda: self.client.search(query, page=self.current_page)  # type: ignore[union-attr]
            )
        elif self.mode == "Trending":
            self._fetch_async(
                lambda: self.client.trending(page=self.current_page)  # type: ignore[union-attr]
            )
        else:
            genre_id = self.current_genre_id
            if genre_id is None:
                return
            sort_by = SORT_OPTIONS.get(self.current_sort, "vote_average.desc")
            try:
                min_votes = int(self.min_votes_var.get())
            except (tk.TclError, ValueError):
                min_votes = DEFAULT_MIN_VOTES
            self._fetch_async(
                lambda: self.client.discover_by_genre(  # type: ignore[union-attr]
                    genre_id,
                    page=self.current_page,
                    sort_by=sort_by,
                    min_votes=min_votes,
                )
            )

    # -- grid -----------------------------------------------------------

    def _clear_grid(self) -> None:
        for card in self.cards:
            card.destroy()
        self.cards = []
        self.movies = []
        for widget in self.scroll_frame.winfo_children():
            if widget is not self.load_more_button:
                widget.destroy()
        self.load_more_button.grid_forget()

    def _display_movies(self, movies: list[Movie], append: bool = False) -> None:
        if not append:
            self._clear_grid()
        if not movies and not append:
            self._show_empty("No movies found.")
            self._set_status("No movies found.")
            return
        if not movies and append:
            self._set_status("No more movies found.")
            return
        self.movies.extend(movies)
        for movie in movies:
            card = MovieCard(
                self.scroll_frame,
                movie,
                self.poster_loader,
                on_select=self._show_detail,
                on_open_tmdb=self._open_tmdb,
            )
            self.cards.append(card)
        self._layout_grid()
        self._set_status(f"Showing {len(self.movies)} movie(s).")

    def _columns(self) -> int:
        width = self.canvas.winfo_width() or 1000
        return max(2, min(6, width // 220))

    def _layout_grid(self) -> None:
        columns = self._columns()
        for index, card in enumerate(self.cards):
            card.grid(
                row=index // columns,
                column=index % columns,
                padx=theme.PAD,
                pady=theme.PAD,
                sticky="n",
            )
        for column in range(columns):
            self.scroll_frame.columnconfigure(column, weight=1)
        if self.mode != "Favorites" and self.cards:
            self.load_more_button.grid(
                row=(len(self.cards) // columns) + 1,
                column=0,
                columnspan=columns,
                pady=20,
            )
        else:
            self.load_more_button.grid_forget()

    def _on_resize(self, _event: tk.Event) -> None:
        if self.cards:
            self._layout_grid()

    def _on_mouse_wheel(self, event: tk.Event) -> None:
        self.canvas.yview_scroll(-1 * (event.delta // 120), "units")

    def _show_empty(self, message: str) -> None:
        label = tk.Label(
            self.scroll_frame,
            text=message,
            bg=theme.BACKGROUND,
            fg=theme.MUTED_TEXT,
            font=theme.BODY_FONT,
            wraplength=600,
            justify="center",
        )
        label.grid(row=0, column=0, padx=20, pady=40)

    def _show_no_key_state(self) -> None:
        self._clear_grid()
        frame = tk.Frame(self.scroll_frame, bg=theme.BACKGROUND)
        frame.grid(row=0, column=0, padx=20, pady=40)
        tk.Label(
            frame,
            text="No TMDb API key configured",
            bg=theme.BACKGROUND,
            fg=theme.TEXT,
            font=theme.TITLE_FONT,
        ).pack(anchor="w", pady=(0, 8))
        tk.Label(
            frame,
            text=(
                "Paste your free TMDb API key below and the app starts right "
                "away. The key is saved in a .env file next to the app, so "
                "you only enter it once. Favorites still work without a key."
            ),
            bg=theme.BACKGROUND,
            fg=theme.MUTED_TEXT,
            font=theme.BODY_FONT,
            wraplength=600,
            justify="left",
        ).pack(anchor="w")
        key_frame = tk.Frame(frame, bg=theme.BACKGROUND)
        key_frame.pack(anchor="w", pady=(16, 0))
        self.api_key_var = tk.StringVar()
        key_entry = ttk.Entry(key_frame, textvariable=self.api_key_var, width=44)
        key_entry.pack(side="left", padx=(0, 8))
        key_entry.bind("<Return>", lambda _e: self._save_api_key())
        ttk.Button(
            key_frame, text="Save API key and start", command=self._save_api_key
        ).pack(side="left")
        ttk.Button(
            frame,
            text="Open TMDb API settings",
            command=lambda: webbrowser.open(TMDB_API_SETTINGS_URL),
        ).pack(anchor="w", pady=(16, 0))
        self._set_status("No TMDb API key configured.")

    def _save_api_key(self) -> None:
        key = self.api_key_var.get().strip()
        if not key:
            self._set_status("Enter an API key first.")
            messagebox.showwarning("Warning", "Enter an API key first.")
            return
        try:
            path = save_api_key(key)
            self.client = TMDbClient(key)
        except (ValueError, OSError, TmdbError) as exc:
            self._set_status(f"Could not save the API key: {exc}")
            messagebox.showerror("Error", f"Could not save the API key:\n{exc}")
            return
        self._clear_grid()
        self._show_empty("API key saved. Loading genres...")
        self._set_status(f"API key saved to {path}. Loading genres...")
        self._load_genres_in_background()

    # -- detail dialog --------------------------------------------------

    def _show_detail(self, movie: Movie) -> None:
        dialog = tk.Toplevel(self)
        dialog.title(movie.title)
        dialog.configure(bg=theme.BACKGROUND)
        dialog.geometry("520x480")
        dialog.transient(self)
        # Centre the dialog over the main window.
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 520) // 2
        y = self.winfo_y() + (self.winfo_height() - 480) // 2
        dialog.geometry(f"520x480+{max(x, 0)}+{max(y, 0)}")

        ttk.Label(dialog, text=movie.title, style="Title.TLabel", wraplength=480).pack(
            anchor="w", padx=16, pady=(16, 4)
        )
        meta_parts = [movie.year, f"Rating: {movie.rating_text}"]
        if movie.vote_count:
            meta_parts.append(f"{movie.vote_count} votes")
        genre_names = [
            name for name, genre_id in self.genres.items() if genre_id in movie.genre_ids
        ]
        if genre_names:
            meta_parts.append(", ".join(sorted(genre_names)))
        ttk.Label(
            dialog, text="  |  ".join(part for part in meta_parts if part)
        ).pack(anchor="w", padx=16, pady=(0, 12))

        overview = tk.Text(
            dialog,
            wrap="word",
            height=10,
            bg=theme.BACKGROUND,
            fg=theme.TEXT,
            font=theme.BODY_FONT,
            relief="flat",
            padx=16,
        )
        overview.insert("1.0", movie.overview or "No overview available.")
        overview.configure(state="disabled")
        overview.pack(fill="both", expand=True, padx=4, pady=4)

        buttons = ttk.Frame(dialog)
        buttons.pack(fill="x", padx=16, pady=16)
        favorite_button = ttk.Button(
            buttons,
            text=(
                "Remove from favorites"
                if self.favorites.is_favorite(movie.id)
                else "Add to favorites"
            ),
        )
        favorite_button.pack(side="left", padx=(0, 8))

        def toggle_favorite() -> None:
            now_favorite = self.favorites.toggle(movie)
            favorite_button.configure(
                text="Remove from favorites" if now_favorite else "Add to favorites"
            )
            self._set_status(
                f"{movie.title} {'added to' if now_favorite else 'removed from'} favorites."
            )

        favorite_button.configure(command=toggle_favorite)
        ttk.Button(
            buttons,
            text="Open on TMDb",
            command=lambda: self._open_tmdb(movie),
        ).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="Close", command=dialog.destroy).pack(side="right")

    def _open_tmdb(self, movie: Movie) -> None:
        webbrowser.open(movie.tmdb_url)

    # -- status ---------------------------------------------------------

    def _set_status(self, message: str) -> None:
        self.status_var.set(message)

    def _set_loading(self, loading: bool) -> None:
        self._loading = loading
        if loading:
            self.progress.start(10)
        else:
            self.progress.stop()


def main() -> None:
    """Create the app window and start the Tk main loop."""
    app = MovieRecommenderApp()
    try:
        app.mainloop()
    finally:
        app.poster_loader.shutdown()
