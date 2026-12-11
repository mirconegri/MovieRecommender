@echo off
REM Build a standalone Windows .exe for Movie Recommender with PyInstaller.
REM Run this on Windows, from the repository root. No Python install is
REM needed to run the resulting exe, only to build it.
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller
pyinstaller --onefile --windowed --name MovieRecommender main.py
echo.
echo Built: dist\MovieRecommender.exe
