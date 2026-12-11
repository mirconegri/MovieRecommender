"""Tests for movierecommender.tmdb with a mocked session (no network)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from movierecommender.models import Movie
from movierecommender.tmdb import TMDbClient, TmdbError


class FakeResponse:
    def __init__(self, payload, status_ok=True):
        self._payload = payload
        self._status_ok = status_ok

    def json(self):
        return self._payload

    def raise_for_status(self):
        if not self._status_ok:
            raise requests.HTTPError("401 Unauthorized")


class FakeSession:
    """Records the last request and returns a canned payload."""

    def __init__(self, payload):
        self.payload = payload
        self.last_url = None
        self.last_params = None

    def get(self, url, params=None, timeout=None):
        self.last_url = url
        self.last_params = params
        return FakeResponse(self.payload)


class FailingSession:
    def get(self, url, params=None, timeout=None):
        raise requests.ConnectionError("no network")


SAMPLE = {
    "id": 550,
    "title": "Fight Club",
    "overview": "An insomniac office worker.",
    "poster_path": "/poster.jpg",
    "release_date": "1999-10-15",
    "vote_average": 8.4,
    "vote_count": 100,
    "popularity": 10.0,
    "genre_ids": [18],
}


class TestTMDbClient(unittest.TestCase):
    def test_missing_api_key_raises(self):
        with self.assertRaises(TmdbError):
            TMDbClient("")

    def test_get_genres(self):
        session = FakeSession({"genres": [{"id": 28, "name": "Action"}]})
        client = TMDbClient("key", session=session)
        self.assertEqual(client.get_genres(), {"Action": 28})
        self.assertTrue(session.last_url.endswith("/genre/movie/list"))
        self.assertEqual(session.last_params["api_key"], "key")

    def test_discover_by_genre_passes_filters(self):
        session = FakeSession({"results": [SAMPLE]})
        client = TMDbClient("key", session=session)
        movies = client.discover_by_genre(28, page=2, min_votes=200)
        self.assertEqual(len(movies), 1)
        self.assertIsInstance(movies[0], Movie)
        self.assertEqual(movies[0].title, "Fight Club")
        self.assertEqual(session.last_params["with_genres"], 28)
        self.assertEqual(session.last_params["page"], 2)
        self.assertEqual(session.last_params["vote_count.gte"], 200)
        self.assertEqual(session.last_params["sort_by"], "vote_average.desc")

    def test_search_empty_query_returns_no_results_without_request(self):
        session = FakeSession({"results": [SAMPLE]})
        client = TMDbClient("key", session=session)
        self.assertEqual(client.search("   "), [])
        self.assertIsNone(session.last_url)

    def test_search_and_trending(self):
        session = FakeSession({"results": [SAMPLE]})
        client = TMDbClient("key", session=session)
        self.assertEqual(len(client.search("fight")), 1)
        self.assertTrue(session.last_url.endswith("/search/movie"))
        self.assertEqual(len(client.trending()), 1)
        self.assertTrue(session.last_url.endswith("/trending/movie/week"))

    def test_movie_details(self):
        session = FakeSession(SAMPLE)
        client = TMDbClient("key", session=session)
        movie = client.movie_details(550)
        self.assertEqual(movie.id, 550)
        self.assertTrue(session.last_url.endswith("/movie/550"))

    def test_http_error_becomes_tmdb_error(self):
        session = FakeSession({"results": []})
        session.get = Mock(return_value=FakeResponse({}, status_ok=False))
        client = TMDbClient("key", session=session)
        with self.assertRaises(TmdbError):
            client.get_genres()

    def test_connection_error_becomes_tmdb_error(self):
        client = TMDbClient("key", session=FailingSession())
        with self.assertRaises(TmdbError):
            client.get_genres()


if __name__ == "__main__":
    unittest.main()
