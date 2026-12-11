"""Tests for movierecommender.models."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from movierecommender.models import Movie


class TestMovieFromTmdb(unittest.TestCase):
    def test_full_payload(self):
        movie = Movie.from_tmdb(
            {
                "id": 550,
                "title": "Fight Club",
                "overview": "An insomniac office worker.",
                "poster_path": "/poster.jpg",
                "backdrop_path": "/backdrop.jpg",
                "release_date": "1999-10-15",
                "vote_average": 8.4,
                "vote_count": 26280,
                "popularity": 61.4,
                "genre_ids": [18, 53],
            }
        )
        self.assertEqual(movie.id, 550)
        self.assertEqual(movie.title, "Fight Club")
        self.assertEqual(movie.year, "1999")
        self.assertEqual(movie.rating_text, "8.4 / 10")
        self.assertEqual(movie.tmdb_url, "https://www.themoviedb.org/movie/550")
        self.assertEqual(movie.genre_ids, [18, 53])

    def test_missing_fields_use_safe_defaults(self):
        movie = Movie.from_tmdb({"id": 1})
        self.assertEqual(movie.title, "Untitled")
        self.assertEqual(movie.year, "")
        self.assertEqual(movie.vote_average, 0.0)
        self.assertEqual(movie.vote_count, 0)
        self.assertEqual(movie.genre_ids, [])
        self.assertIsNone(movie.poster_path)

    def test_to_dict_round_trip(self):
        movie = Movie.from_tmdb(
            {"id": 42, "title": "Test", "release_date": "2020-01-02",
             "vote_average": 7.5, "vote_count": 10, "genre_ids": [28]}
        )
        restored = Movie.from_tmdb(movie.to_dict())
        self.assertEqual(restored, movie)


if __name__ == "__main__":
    unittest.main()
