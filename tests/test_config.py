"""Tests for movierecommender.config (no network, no real key)."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from movierecommender import config


class TestConfig(unittest.TestCase):
    def test_get_api_key_reads_environment(self):
        with patch.dict(os.environ, {"TMDB_API_KEY": "  secret-key  "}, clear=True):
            self.assertEqual(config.get_api_key(load_env_file=False), "secret-key")
            self.assertTrue(config.has_api_key())

    def test_get_api_key_empty_when_unset(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(config.get_api_key(load_env_file=False), "")
            self.assertFalse(config.has_api_key())

    def test_load_dotenv_reads_file_and_does_not_overwrite_env(self):
        with patch.dict(os.environ, {"TMDB_API_KEY": "from-env"}, clear=True):
            dotenv = Path(self._tmp_dir()) / ".env"
            dotenv.write_text(
                "# comment\nTMDB_API_KEY=from-file\nOTHER=value\n",
                encoding="utf-8",
            )
            values = config.load_dotenv(dotenv)
            self.assertEqual(values["TMDB_API_KEY"], "from-file")
            self.assertEqual(values["OTHER"], "value")
            # Existing environment wins over the file.
            self.assertEqual(os.environ["TMDB_API_KEY"], "from-env")

    def test_load_dotenv_missing_file_returns_empty(self):
        self.assertEqual(config.load_dotenv(Path("/nonexistent/.env")), {})

    def test_save_api_key_writes_file_and_sets_env(self):
        dotenv = Path(self._tmp_dir()) / ".env"
        with patch.dict(os.environ, {}, clear=True):
            path = config.save_api_key("  new-key  ", dotenv)
            self.assertEqual(path, dotenv)
            self.assertEqual(os.environ["TMDB_API_KEY"], "new-key")
            self.assertEqual(dotenv.read_text(encoding="utf-8"), "TMDB_API_KEY=new-key\n")

    def test_save_api_key_replaces_existing_key_and_keeps_other_lines(self):
        dotenv = Path(self._tmp_dir()) / ".env"
        dotenv.write_text("OTHER=value\nTMDB_API_KEY=old-key\n", encoding="utf-8")
        with patch.dict(os.environ, {}, clear=True):
            config.save_api_key("new-key", dotenv)
            self.assertEqual(
                dotenv.read_text(encoding="utf-8"),
                "OTHER=value\nTMDB_API_KEY=new-key\n",
            )

    def test_save_api_key_rejects_empty_key(self):
        dotenv = Path(self._tmp_dir()) / ".env"
        with self.assertRaises(ValueError):
            config.save_api_key("   ", dotenv)
        self.assertFalse(dotenv.exists())

    def test_defaults(self):
        self.assertEqual(config.DEFAULT_MIN_VOTES, 200)
        self.assertEqual(config.DEFAULT_PAGE_SIZE, 20)
        self.assertIn("Top rated", config.SORT_OPTIONS)
        self.assertEqual(config.SORT_OPTIONS["Top rated"], "vote_average.desc")

    @staticmethod
    def _tmp_dir():
        import tempfile

        return tempfile.mkdtemp()


if __name__ == "__main__":
    unittest.main()
