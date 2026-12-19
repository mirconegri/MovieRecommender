# Movie Recommender

[![Python](https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

> **[Visit the project website](https://movierecommender.mirconegri.com)**

A desktop GUI application that recommends top-rated movies by genre using the TMDb API, displaying posters and ratings in a scrollable, dark, Netflix-inspired interface.

Built to solve a specific friction point: streaming platforms surface what they want to promote, not what is objectively highest-rated in a genre. This tool queries TMDb directly, filters by minimum vote count to avoid statistical noise, and pages through results so previously seen titles can be skipped without leaving the app.

> This branch keeps the original single-file version of the app. The current modular version (2.0.1, with search, trending, sorting, a detail dialog and favorites) lives on the `main` branch.

## Table of Contents

- [Preview](#preview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Configuration and Environment](#configuration-and-environment)
- [Contributing](#contributing)
- [License](#license)

## Preview

| Main interface at startup | Genre dropdown |
|:---:|:---:|
| ![Main interface at startup](images/screenshot0.png) | ![Genre dropdown open](images/screenshot1.png) |

| Animation results grid | Action results grid |
|:---:|:---:|
| ![Animation results in the poster grid](images/screenshot2.png) | ![Action results in the poster grid](images/screenshot3.png) |

**Crime results grid**

<p align="center"><img src="images/screenshot4.png" alt="Crime results in the poster grid"></p>

This version has no movie detail dialog: double-clicking a poster opens the movie's TMDb page in the browser.

## Features

- Genre-based discovery via TMDb's `discover` endpoint — results sorted by `vote_average` descending, filtered to titles with at least 200 votes to avoid low-sample noise
- Scrollable 5-column poster grid displaying title, release year, and rating for up to 20 titles per page
- **"I've already seen these movies"** pagination button — loads the next batch for the same genre without resetting the genre selection
- Double-click any poster to open the movie's TMDb page in the system default browser
- Custom dark `ttk` theme throughout — no external UI library required

## Tech Stack

- **Language:** Python 3
- **GUI:** Tkinter / `ttk`
- **Image handling:** Pillow (`PIL`)
- **HTTP:** `requests`
- **Data source:** [TMDb API v3](https://developer.themoviedb.org/docs)

## Project Structure

```
MovieRecommender/
├── main.py              # Application entry point — UI, TMDb fetch, poster grid
├── requirements.txt
├── images/
│   ├── screenshot0.png
│   ├── screenshot1.png
│   ├── screenshot2.png
│   ├── screenshot3.png
│   └── screenshot4.png
├── README.md
├── CONTRIBUTING.md
└── LICENSE
```

## Getting Started

### Prerequisites

- Python 3
- A free TMDb API key — see [Configuration and Environment](#configuration-and-environment)

### Installation

```bash
git clone https://github.com/mirconegri/MovieRecommender.git
cd MovieRecommender
git checkout old-version
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Configure your API key first (see below), then run:

```bash
python3 main.py
```

1. Select a genre from the dropdown
2. Click **Recommend Movies**
3. Browse the poster grid — double-click any title to open its TMDb page
4. Click **I've already seen these movies** to load the next page

## Configuration and Environment

The TMDb API key is set as a constant at the top of `main.py`:

```python
API_KEY = "YOUR PERSONAL API KEY"
```

To obtain a key:

1. Create a free account at [themoviedb.org](https://www.themoviedb.org/)
2. Go to **Settings > API** and generate a key
3. Replace the `YOUR PERSONAL API KEY` placeholder in `main.py` with your key

With the placeholder or an invalid key, the app still opens, but the genre dropdown stays empty and no movies can be fetched: this version does not check the HTTP status of TMDb responses, so an authentication error simply yields no genres. Only a network failure at startup (for example, no connection) shows an error dialog, and the app exits before the main window opens.

> The key is embedded directly in source rather than read from an environment variable. If you fork this project, ensure `main.py` is excluded from any public commits that contain a real key — or refactor to read from `os.environ` instead.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute.

Maintained by **Mirco Negri** — Computer Science @ UniTrento.

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
