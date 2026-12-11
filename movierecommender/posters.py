"""Poster loading, with in-memory and on-disk caching.

Posters come from TMDb, are resized with Pillow, and cached under
``~/.cache/movierecommender/posters``. Loading runs on a background
thread; a plain placeholder is used when there is no poster or a
download fails. This module does not use Tkinter.
"""

from __future__ import annotations

import hashlib
import io
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable

import requests
from PIL import Image, ImageDraw

from .config import IMAGE_BASE_URL, POSTER_CACHE_DIR, POSTER_SIZE_SMALL

DEFAULT_POSTER_SIZE = (200, 300)
PLACEHOLDER_COLOR = (38, 38, 38)
PLACEHOLDER_TEXT_COLOR = (150, 150, 150)


def _safe_filename(poster_path: str, size: str) -> str:
    digest = hashlib.sha256(f"{size}:{poster_path}".encode("utf-8")).hexdigest()[:16]
    clean = re.sub(r"[^A-Za-z0-9_.-]", "_", poster_path.strip("/"))
    return f"{digest}_{clean or 'poster'}.jpg"


def make_placeholder(size: tuple[int, int] = DEFAULT_POSTER_SIZE) -> Image.Image:
    """Generate a simple dark placeholder image of the given size."""
    image = Image.new("RGB", size, PLACEHOLDER_COLOR)
    draw = ImageDraw.Draw(image)
    text = "No poster"
    # Roughly centre the text without depending on a font file.
    text_x = max(8, (size[0] - len(text) * 8) // 2)
    text_y = max(8, size[1] // 2 - 8)
    draw.text((text_x, text_y), text, fill=PLACEHOLDER_TEXT_COLOR)
    return image


class PosterLoader:
    """Fetch, resize and cache movie posters."""

    def __init__(
        self,
        cache_dir: Path | str = POSTER_CACHE_DIR,
        size: str = POSTER_SIZE_SMALL,
        max_workers: int = 4,
        session: requests.Session | None = None,
    ) -> None:
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.size = size
        self.session = session or requests.Session()
        self._memory_cache: dict[str, Image.Image] = {}
        self._lock = threading.Lock()
        self._executor = ThreadPoolExecutor(max_workers=max_workers)

    def poster_url(self, poster_path: str) -> str:
        return f"{IMAGE_BASE_URL}/{self.size}{poster_path}"

    def _cache_path(self, poster_path: str) -> Path:
        return self.cache_dir / _safe_filename(poster_path, self.size)

    def get_poster(
        self, poster_path: str | None, size: tuple[int, int] = DEFAULT_POSTER_SIZE
    ) -> Image.Image:
        """Return a poster image synchronously (cached when possible)."""
        if not poster_path:
            return make_placeholder(size)
        cache_key = f"{self.size}:{poster_path}"
        with self._lock:
            cached = self._memory_cache.get(cache_key)
        if cached is not None:
            return cached.copy() if cached.size != size else cached

        image: Image.Image | None = None
        cache_path = self._cache_path(poster_path)
        if cache_path.is_file():
            try:
                image = Image.open(cache_path).convert("RGB")
            except (OSError, ValueError):
                image = None
        if image is None:
            try:
                response = self.session.get(self.poster_url(poster_path), timeout=10)
                response.raise_for_status()
                image = Image.open(io.BytesIO(response.content)).convert("RGB")
                image.save(cache_path, format="JPEG")
            except (requests.RequestException, OSError, ValueError):
                return make_placeholder(size)
        if image.size != size:
            image = image.resize(size, Image.LANCZOS)
        with self._lock:
            self._memory_cache[cache_key] = image
        return image

    def get_poster_async(
        self,
        poster_path: str | None,
        callback: Callable[[Image.Image], None],
        size: tuple[int, int] = DEFAULT_POSTER_SIZE,
    ) -> None:
        """Fetch a poster in the background, then call ``callback(image)``."""
        self._executor.submit(self._load_and_call, poster_path, callback, size)

    def _load_and_call(
        self,
        poster_path: str | None,
        callback: Callable[[Image.Image], None],
        size: tuple[int, int],
    ) -> None:
        try:
            callback(self.get_poster(poster_path, size))
        except Exception:
            callback(make_placeholder(size))

    def shutdown(self) -> None:
        self._executor.shutdown(wait=False)
