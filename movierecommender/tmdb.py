"""TMDb API client.

All network access goes through :class:`TMDbClient`, which owns a
``requests.Session`` (injectable, so tests can pass a mock). Failures
raise :class:`TmdbError`; nothing here exits the app or shows a dialog.
"""

from __future__ import annotations

import requests

from .config import BASE_URL, DEFAULT_MIN_VOTES, REQUEST_TIMEOUT_SECONDS
from .models import Movie


class TmdbError(Exception):
    """Raised when a TMDb request fails or returns unusable data."""


class TMDbClient:
    """Small client for the TMDb API v3."""

    def __init__(
        self,
        api_key: str,
        session: requests.Session | None = None,
        timeout: int = REQUEST_TIMEOUT_SECONDS,
    ) -> None:
        if not api_key:
            raise TmdbError("No TMDb API key configured. Set TMDB_API_KEY.")
        self.api_key = api_key
        self.session = session or requests.Session()
        self.timeout = timeout

    def _get(self, path: str, params: dict | None = None) -> dict:
        query = {"api_key": self.api_key, "language": "en-US"}
        if params:
            query.update(params)
        try:
            response = self.session.get(
                f"{BASE_URL}{path}", params=query, timeout=self.timeout
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise TmdbError(f"TMDb request failed ({path}): {exc}") from exc
        try:
            data = response.json()
        except ValueError as exc:
            raise TmdbError(f"TMDb returned an invalid response ({path}).") from exc
        if not isinstance(data, dict):
            raise TmdbError(f"TMDb returned an unexpected response ({path}).")
        return data

    @staticmethod
    def _movies_from(data: dict) -> list[Movie]:
        return [Movie.from_tmdb(item) for item in data.get("results", [])]

    def get_genres(self) -> dict[str, int]:
        """Return a mapping of genre name to TMDb genre id."""
        data = self._get("/genre/movie/list")
        return {
            str(genre["name"]): int(genre["id"])
            for genre in data.get("genres", [])
            if "name" in genre and "id" in genre
        }

    def discover_by_genre(
        self,
        genre_id: int,
        page: int = 1,
        sort_by: str = "vote_average.desc",
        min_votes: int = DEFAULT_MIN_VOTES,
    ) -> list[Movie]:
        """Top movies for a genre, sorted as requested.

        ``min_votes`` filters out low-sample titles; pass 0 to disable.
        """
        params: dict[str, object] = {
            "sort_by": sort_by,
            "with_genres": genre_id,
            "page": page,
        }
        if min_votes:
            params["vote_count.gte"] = min_votes
        return self._movies_from(self._get("/discover/movie", params))

    def search(self, query: str, page: int = 1) -> list[Movie]:
        """Search movies by title."""
        if not query.strip():
            return []
        return self._movies_from(
            self._get("/search/movie", {"query": query.strip(), "page": page})
        )

    def trending(self, page: int = 1) -> list[Movie]:
        """Trending movies of the week."""
        return self._movies_from(self._get("/trending/movie/week", {"page": page}))

    def movie_details(self, movie_id: int) -> Movie:
        """Full details for one movie."""
        return Movie.from_tmdb(self._get(f"/movie/{movie_id}"))
