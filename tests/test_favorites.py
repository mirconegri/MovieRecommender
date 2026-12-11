"""Tests for movierecommender.favorites using tmp_path."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from movierecommender.favorites import FavoritesStore
from movierecommender.models import Movie


def make_movie(movie_id, title="Title"):
    return Movie(id=movie_id, title=title, vote_average=8.0, vote_count=10)


class TestFavoritesStore(unittest.TestCase):
    def setUp(self):
        import tempfile

        self.tmp = Path(tempfile.mkdtemp())
        self.store = FavoritesStore(self.tmp / "favorites.json")

    def test_empty_when_file_missing(self):
        self.assertEqual(self.store.load(), [])
        self.assertFalse(self.store.is_favorite(1))

    def test_add_and_list_newest_first(self):
        self.assertTrue(self.store.add(make_movie(1, "First")))
        self.assertTrue(self.store.add(make_movie(2, "Second")))
        self.assertEqual([m.id for m in self.store.load()], [2, 1])

    def test_add_duplicate_returns_false(self):
        self.store.add(make_movie(1))
        self.assertFalse(self.store.add(make_movie(1)))
        self.assertEqual(len(self.store.load()), 1)

    def test_remove_and_toggle(self):
        self.store.add(make_movie(1))
        self.assertTrue(self.store.remove(1))
        self.assertFalse(self.store.remove(1))
        self.assertTrue(self.store.toggle(make_movie(2)))
        self.assertTrue(self.store.is_favorite(2))
        self.assertFalse(self.store.toggle(make_movie(2)))
        self.assertFalse(self.store.is_favorite(2))

    def test_corrupt_file_is_treated_as_empty(self):
        self.store.path.write_text("not json {", encoding="utf-8")
        self.assertEqual(self.store.load(), [])

    def test_clear(self):
        self.store.add(make_movie(1))
        self.store.clear()
        self.assertEqual(self.store.load(), [])


if __name__ == "__main__":
    unittest.main()
