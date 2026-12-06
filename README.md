# Event Reminder Application

Software Engineering PBL project.

## Features
- Add, view, edit and delete events
- Store event title, description, date, time and reminder lead time
- View events ordered by date and time
- JSON API to list, create and delete events

## Technologies
- Python and Flask
- HTML and CSS
- SQLite database

## Run locally
1. Install Python 3.
2. Open a terminal in this project folder.
3. Install dependencies: `pip install -r requirements.txt`
4. Start the application: `python app.py`
5. Open `http://127.0.0.1:5000` in your browser.

The SQLite database file `events.db` is created automatically when the app starts.

## Project contents
- `app.py`: Flask routes, database setup and JSON API
- `templates/`: HTML pages
- `static/style.css`: page styling
- `APIs/API-Documentation.md`: API route documentation
