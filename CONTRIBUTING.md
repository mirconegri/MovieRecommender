# Contributing to Movie Recommender

Contributions are welcome — especially UI improvements, new TMDb-powered views, and test coverage for the app window.

## How to contribute

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/your-feature`).
3. Commit your changes with a clear message in English.
4. Open a Pull Request describing what changed and how it was tested.

For bugs or feature ideas, open an [Issue](https://github.com/mirconegri/MovieRecommender/issues).

## Guidelines

- Never commit a real TMDb API key. The key is read from the `TMDB_API_KEY` environment variable or a `.env` file (see `.env.example`); `.env` is ignored by git. Keep it that way.
- The app is a modular Tkinter application: `main.py` is only the entry point and the code lives in the `movierecommender` package (`config`, `tmdb`, `models`, `posters`, `theme`, `widgets`, `favorites`, `app`). Keep new code in the module it belongs to and do not reintroduce a single-file structure.
- If you add a dependency, add it to `requirements.txt` and note it in the Tech Stack section in `README.md`. Do not add dependencies that are imported nowhere.
- Keep `__version__` in `movierecommender/__init__.py` in sync with the release tag: releases are published by pushing a `v*.*.*` tag (see `.github/workflows/release.yml`), and the version constant must match it.
- Test with `python3 -m unittest discover -s tests -v`, then run `python3 main.py` with your own TMDb key and check the genre flow, poster grid, pagination, and double-click-to-open behaviour.
- Screenshots in `images/` are referenced by the README — if you change the UI, update the matching screenshot.
