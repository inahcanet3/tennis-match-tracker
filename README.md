# Tennis Match Tracker

A desktop Python application for recording tennis results, tracking performance, and estimating future matchups.

## Features
- Record match date, opponent, result, score, ratings, and notes.
- Store match and opponent information in a SQLite database.
- View wins, losses, total matches, win percentage, and average self-rating.
- Browse match history.
- Estimate a future matchup from recorded results and player ratings.

## Project structure
```text
tennis-match-tracker/
├── backend/
├── database/
├── frontend/
├── plans/
├── main.py
├── requirements.txt
├── start.bat
└── start.command
```

## Run on macOS
1. Install Python 3 if needed.
2. Open Terminal and move into this folder.
3. Run `chmod +x start.command` once.
4. Run `./start.command`.

You can also run `python3 main.py`.

## Run on Windows
Double-click `start.bat`. It launches the Python application from the project folder.

## Database
The SQLite database is created automatically at `database/tennis_tracker.db` the first time the app launches. It stores opponents and match records.

## Prediction note
The matchup estimate is a simple baseline using the user's recorded win percentage and rating difference. It is intended as a starting point for the project, not a statistically validated forecast.

## Requirements
Python 3 with Tkinter and SQLite support. No third-party packages are required.

## GitHub
Push the complete project folder to the `inahcanet3/tennis-match-tracker` repository. Make the repository public or invite `robertcalvertuop` as a collaborator so the instructor can clone it.
