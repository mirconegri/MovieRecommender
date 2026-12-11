"""Configuration for Movie Recommender.

The TMDb API key is never hardcoded. It comes from the
``TMDB_API_KEY`` environment variable, from a ``.env`` file, or from
the key the user types into the app itself (see :func:`save_api_key`:
it is written to a ``.env`` file next to the app, or next to the
``.exe`` for the standalone Windows build). The ``.env`` file is
loaded by hand, so there is no ``python-dotenv`` dependency.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_BASE_URL = "https://image.tmdb.org/t/p"
TMDB_WEBSITE_URL = "https://www.themoviedb.org"
TMDB_API_SETTINGS_URL = "https://www.themoviedb.org/settings/api"

# Poster sizes served by TMDb (``w200`` is the default grid size).
POSTER_SIZE_SMALL = "w200"
POSTER_SIZE_MEDIUM = "w342"
POSTER_SIZE_LARGE = "w500"
BACKDROP_SIZE = "w780"

DEFAULT_MIN_VOTES = 200
DEFAULT_PAGE_SIZE = 20
DEFAULT_SORT = "vote_average.desc"
REQUEST_TIMEOUT_SECONDS = 10

CACHE_DIR = Path.home() / ".cache" / "movierecommender"
POSTER_CACHE_DIR = CACHE_DIR / "posters"
DATA_DIR = Path.home() / ".local" / "share" / "movierecommender"
FAVORITES_PATH = DATA_DIR / "favorites.json"

SORT_OPTIONS = {
    "Top rated": "vote_average.desc",
    "Most popular": "popularity.desc",
    "Newest": "release_date.desc",
    "Title A-Z": "title.asc",
}


def _app_dir() -> Path:
    # For the standalone .exe, the app lives next to the executable;
    # otherwise it lives in the project root.
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def _candidate_dotenv_paths() -> list[Path]:
    """Return .env locations to check, in priority order."""
    package_root = Path(__file__).resolve().parent.parent
    candidates = [
        Path.cwd() / ".env",
        _app_dir() / ".env",
        package_root / ".env",
        Path.home() / ".env",
    ]
    seen: list[Path] = []
    for path in candidates:
        if path not in seen:
            seen.append(path)
    return seen


def dotenv_path_for_saving() -> Path:
    """Return the .env file to write a key to: next to the app, else home."""
    app_dir = _app_dir()
    if os.access(app_dir, os.W_OK):
        return app_dir / ".env"
    return Path.home() / ".env"


def save_api_key(api_key: str, dotenv_path: Path | str | None = None) -> Path:
    """Save a TMDb API key to a .env file and to this process.

    Other lines in the file are kept, and an existing TMDB_API_KEY
    line is replaced instead of duplicated. Raises ValueError for
    an empty key.
    """
    key = api_key.strip()
    if not key:
        raise ValueError("API key must not be empty.")
    path = Path(dotenv_path) if dotenv_path else dotenv_path_for_saving()
    lines: list[str] = []
    if path.is_file():
        lines = path.read_text(encoding="utf-8").splitlines()
    replaced = False
    for index, line in enumerate(lines):
        if line.strip().startswith("TMDB_API_KEY="):
            lines[index] = f"TMDB_API_KEY={key}"
            replaced = True
    if not replaced:
        lines.append(f"TMDB_API_KEY={key}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ["TMDB_API_KEY"] = key
    return path


def load_dotenv(dotenv_path: Path | str | None = None) -> dict[str, str]:
    # Existing environment variables are never overwritten.
    path = Path(dotenv_path) if dotenv_path else None
    if path is None:
        for candidate in _candidate_dotenv_paths():
            if candidate.is_file():
                path = candidate
                break
    if path is None or not path.is_file():
        return {}

    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            values[key] = value
            os.environ.setdefault(key, value)
    return values


def get_api_key(load_env_file: bool = True) -> str:
    if load_env_file:
        load_dotenv()
    return os.environ.get("TMDB_API_KEY", "").strip()


def has_api_key() -> bool:
    return bool(get_api_key())
