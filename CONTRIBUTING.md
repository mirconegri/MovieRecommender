# Contributing to Movie Recommender

Contributions are welcome — especially the known cleanup item of reading the TMDb key from the environment instead of embedding it in source, and UI improvements. This branch is the archived single-file version; new features belong on `main`.

## How to contribute

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/your-feature`).
3. Commit your changes with a clear message in English.
4. Open a Pull Request describing what changed and how it was tested.

For bugs or feature ideas, open an [Issue](https://github.com/mirconegri/MovieRecommender/issues).

## Guidelines

- Never commit a real TMDb API key. `main.py` ships with the `YOUR PERSONAL API KEY` placeholder — keep it that way.
- The app is a single-file Tkinter application (`main.py`) with no build step; keep it that way unless a split is discussed in an issue first.
- If you add a dependency, add it to `requirements.txt` and note it in the Tech Stack section in `README.md`. Do not add dependencies that are imported nowhere.
- Test by running `python3 main.py` with your own TMDb key and checking the genre flow, poster grid, pagination, and double-click-to-open behaviour.
- Screenshots in `images/` are referenced by the README — if you change the UI, update the matching screenshot.
