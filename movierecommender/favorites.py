"""Favorites: movies saved as JSON in the user's data directory.

A missing file means no favorites yet, and a corrupt file is treated
as empty instead of crashing the app.
"""

from __future__ import annotations

import json
from pathlib import Path

from .config import FAVORITES_PATH
from .models import Movie


class FavoritesStore:
    """Persist favorite movies as a JSON list of movie dicts."""

    def __init__(self, path: Path | str = FAVORITES_PATH) -> None:
        self.path = Path(path)

    def load(self) -> list[Movie]:
        """Return saved favorites, newest first. Never raises on bad data."""
        if not self.path.is_file():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        if not isinstance(data, list):
            return []
        movies: list[Movie] = []
        for item in data:
            if isinstance(item, dict):
                try:
                    movies.append(Movie.from_tmdb(item))
                except (TypeError, ValueError):
                    continue
        return movies

    def _save(self, movies: list[Movie]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            [movie.to_dict() for movie in movies], indent=2, ensure_ascii=False
        )
        self.path.write_text(payload, encoding="utf-8")

    def add(self, movie: Movie) -> bool:
        """Add a movie. Returns False when it was already a favorite."""
        movies = self.load()
        if any(item.id == movie.id for item in movies):
            return False
        movies.insert(0, movie)
        self._save(movies)
        return True

    def remove(self, movie_id: int) -> bool:
        """Remove a movie by id. Returns False when it was not saved."""
        movies = self.load()
        kept = [item for item in movies if item.id != movie_id]
        if len(kept) == len(movies):
            return False
        self._save(kept)
        return True

    def toggle(self, movie: Movie) -> bool:
        """Add when missing, remove when present. Returns True if now saved."""
        if self.is_favorite(movie.id):
            self.remove(movie.id)
            return False
        self.add(movie)
        return True

    def is_favorite(self, movie_id: int) -> bool:
        return any(item.id == movie_id for item in self.load())

    def clear(self) -> None:
        self._save([])
