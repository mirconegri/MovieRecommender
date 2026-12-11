# Movie Recommender

[![Python](https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

> **[Visit the project website](https://movierecommender.mirconegri.com)**

A desktop GUI application that recommends top-rated movies by genre using the TMDb API, displaying posters and ratings in a scrollable, dark, Netflix-inspired interface.

Built to solve a specific friction point: streaming platforms surface what they want to promote, not what is objectively highest-rated in a genre. This tool queries TMDb directly, filters by minimum vote count to avoid statistical noise, and pages through results so previously seen titles can be skipped without leaving the app. Version 2.0 rebuilds the original single-file app as a modular package, and adds title search, trending movies, sorting, a detail view and locally saved favorites.

## Table of Contents

- [Preview](#preview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Configuration and Environment](#configuration-and-environment)
- [Tests](#tests)
- [Contributing](#contributing)
- [License](#license)

## Preview

| Discover | Movie Detail |
|:---:|:---:|
| ![Discover view](images/screenshot-discover.png) | ![Movie detail dialog](images/screenshot-detail.png) |

| Favorites | API Key Entry |
|:---:|:---:|
| ![Favorites view](images/screenshot-favorites.png) | ![API key entry](images/screenshot-apikey.png) |

The screenshots were taken with sample data and generated placeholder posters, so the layout can be shown without a real API key. With a key configured, the app shows real TMDb posters and data.

## Features

- Genre-based discovery via TMDb's `discover` endpoint, sorted by rating, popularity, release date or title, and filtered by minimum vote count to avoid low-sample noise
- Title search and a weekly trending view, alongside the genre discovery view
- Scrollable poster grid that adapts its number of columns to the window width, displaying title, release year, rating badge and vote count
- Movie detail dialog with overview, rating, vote count, release year and genres, plus buttons to open the movie on TMDb and to add or remove it from favorites
- Favorites saved locally as JSON in the user's data directory, available without an API key
- Posters loaded in the background and cached on disk, so the interface never freezes while images download
- "Load more" pagination that loads the next batch for the same genre, search or trending list without resetting the selection
- Double-click any poster to open the movie's TMDb page in the system default browser
- Custom dark theme throughout, defined in a single theme module, with no external UI library required
- Starts without an API key: it shows an empty state explaining how to get one instead of exiting
- In-app API key entry: paste the key into the app on the first run and it is saved next to the app, so there is nothing to edit by hand

## Tech Stack

- **Language:** Python 3.12
- **GUI:** Tkinter / `ttk`
- **Image handling:** Pillow (`PIL`)
- **HTTP:** `requests`
- **Data source:** [TMDb API v3](https://developer.themoviedb.org/docs)
- **Tests:** Python standard library `unittest`

## Project Structure

```
MovieRecommender/
├── main.py                     # Thin entry point only
├── movierecommender/
│   ├── __init__.py
│   ├── app.py                  # Main window: header, controls, modes, grid, detail dialog
│   ├── config.py               # API key from env / .env, URLs, cache and data paths
│   ├── favorites.py            # Favorites store (JSON in the user data directory)
│   ├── models.py               # Movie dataclass
│   ├── posters.py              # Poster loading, resizing and disk/memory caching
│   ├── theme.py                # Dark theme: colours, fonts and ttk styles
│   ├── tmdb.py                 # TMDb API client
│   └── widgets.py              # MovieCard, RatingBadge, SearchBar
├── tests/
│   ├── test_config.py
│   ├── test_favorites.py
│   ├── test_models.py
│   └── test_tmdb.py
├── images/
│   ├── screenshot-discover.png
│   ├── screenshot-detail.png
│   ├── screenshot-favorites.png
│   └── screenshot-apikey.png
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── CONTRIBUTING.md
└── LICENSE
```

The previous single-file version is kept on the `old-version` branch.

## Getting Started

### Download the Windows app

No Python install is needed to run the app on Windows: download `MovieRecommender.exe` from the [Releases page](https://github.com/mirconegri/MovieRecommender/releases) and double-click it. On the first run, paste your free TMDb API key into the app itself — it is saved next to the `.exe` and you only enter it once (see [Configuration and Environment](#configuration-and-environment)).

The `.exe` is built automatically by GitHub Actions on every version tag (`v*.*.*`) using PyInstaller, and attached to the release. To make a new release, push a tag, for example `git tag v2.0.0 && git push origin v2.0.0`.

### Prerequisites

- Python 3.12
- A free TMDb API key — see [Configuration and Environment](#configuration-and-environment)

### Installation

```bash
git clone https://github.com/mirconegri/MovieRecommender.git
cd MovieRecommender
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Configure your API key first (see below), then run:

```bash
python3 main.py
```

1. Select a genre from the dropdown, or type a title in the search box
2. Click **Recommend Movies**, or press Enter in the search box
3. Browse the poster grid — click any title to open its detail dialog, double-click to open it on TMDb
4. Click **Load more movies** to load the next page
5. Use the **Trending** tab for the week's trending movies, and **Favorites** for the movies you saved

## Configuration and Environment

The easiest way to set the TMDb API key is inside the app: on the first run, paste the key into the field on the "No TMDb API key configured" screen and click **Save API key and start**. The key is saved in a `.env` file next to the app (or next to the `.exe` for the standalone Windows build), so you only enter it once. The **Change API key** button shows that screen again at any time.

The key can also be set the manual way, from the `TMDB_API_KEY` environment variable, or from a `.env` file in the project root, the current working directory, or the home directory. It is never hardcoded in the source. Copy `.env.example` to `.env` and fill it in:

```bash
cp .env.example .env
```

```env
TMDB_API_KEY=your_key_here
```

To obtain a key:

1. Create a free account at [themoviedb.org](https://www.themoviedb.org/)
2. Go to **Settings > API** and generate a key
3. Set `TMDB_API_KEY` as above

Without a valid key the app starts and shows an empty state explaining how to get one. Favorites still work without a key.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The tests use the standard library only, mock all network access, and need no API key.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute.

Maintained by **Mirco Negri** — Computer Science @ UniTrento.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
