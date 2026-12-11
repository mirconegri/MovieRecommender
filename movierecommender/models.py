"""Data models for Movie Recommender."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Movie:
    """A single movie as returned by the TMDb API."""

    id: int
    title: str
    overview: str = ""
    poster_path: str | None = None
    backdrop_path: str | None = None
    release_date: str = ""
    vote_average: float = 0.0
    vote_count: int = 0
    popularity: float = 0.0
    genre_ids: list[int] = field(default_factory=list)

    @classmethod
    def from_tmdb(cls, data: dict) -> "Movie":
        # TMDb results are not always complete, so fall back to safe defaults.
        try:
            vote_average = float(data.get("vote_average") or 0.0)
        except (TypeError, ValueError):
            vote_average = 0.0
        try:
            vote_count = int(data.get("vote_count") or 0)
        except (TypeError, ValueError):
            vote_count = 0
        try:
            popularity = float(data.get("popularity") or 0.0)
        except (TypeError, ValueError):
            popularity = 0.0
        genre_ids = data.get("genre_ids") or []
        return cls(
            id=int(data.get("id") or 0),
            title=str(data.get("title") or data.get("name") or "Untitled"),
            overview=str(data.get("overview") or ""),
            poster_path=data.get("poster_path"),
            backdrop_path=data.get("backdrop_path"),
            release_date=str(data.get("release_date") or ""),
            vote_average=vote_average,
            vote_count=vote_count,
            popularity=popularity,
            genre_ids=[int(g) for g in genre_ids if isinstance(g, int)],
        )

    @property
    def year(self) -> str:
        return self.release_date[:4] if self.release_date else ""

    @property
    def rating_text(self) -> str:
        return f"{self.vote_average:.1f} / 10"

    @property
    def tmdb_url(self) -> str:
        return f"https://www.themoviedb.org/movie/{self.id}"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "overview": self.overview,
            "poster_path": self.poster_path,
            "backdrop_path": self.backdrop_path,
            "release_date": self.release_date,
            "vote_average": self.vote_average,
            "vote_count": self.vote_count,
            "popularity": self.popularity,
            "genre_ids": list(self.genre_ids),
        }
