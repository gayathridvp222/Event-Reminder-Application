from flask import Flask, render_template, request, redirect, url_for, jsonify, abort
import sqlite3
from pathlib import Path
from datetime import datetime

app = Flask(__name__)
DATABASE = Path(__file__).with_name("events.db")


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def create_table():
    connection = get_db_connection()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            event_date TEXT NOT NULL,
            event_time TEXT NOT NULL,
            reminder_minutes INTEGER NOT NULL DEFAULT 15
        )
    """)
    connection.commit()
    connection.close()


@app.route("/")
def home():
    connection = get_db_connection()
    events = connection.execute(
        "SELECT * FROM events ORDER BY event_date, event_time"
    ).fetchall()
    connection.close()
    return render_template("index.html", events=events)


@app.route("/add", methods=["GET", "POST"])
def add_event():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        event_date = request.form.get("event_date", "")
        event_time = request.form.get("event_time", "")
        reminder = request.form.get("reminder_minutes", "15")

        if not title or not event_date or not event_time:
            return "Title, date and time are required.", 400

        try:
            reminder = int(reminder)
            if reminder < 0:
                raise ValueError
            datetime.strptime(event_date, "%Y-%m-%d")
            datetime.strptime(event_time, "%H:%M")
        except ValueError:
            return "Enter a valid date, time and non-negative reminder value.", 400

        connection = get_db_connection()
        connection.execute("""
            INSERT INTO events (title, description, event_date, event_time, reminder_minutes)
            VALUES (?, ?, ?, ?, ?)
        """, (title, description, event_date, event_time, reminder))
        connection.commit()
        connection.close()
        return redirect(url_for("home"))

    return render_template("form.html", event=None, page_title="Add Event")


@app.route("/edit/<int:event_id>", methods=["GET", "POST"])
def edit_event(event_id):
    connection = get_db_connection()
    event = connection.execute(
        "SELECT * FROM events WHERE id = ?", (event_id,)
    ).fetchone()

    if event is None:
        connection.close()
        abort(404)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        event_date = request.form.get("event_date", "")
        event_time = request.form.get("event_time", "")
        reminder = request.form.get("reminder_minutes", "15")

        if not title or not event_date or not event_time:
            connection.close()
            return "Title, date and time are required.", 400

        try:
            reminder = int(reminder)
            if reminder < 0:
                raise ValueError
            datetime.strptime(event_date, "%Y-%m-%d")
            datetime.strptime(event_time, "%H:%M")
        except ValueError:
            connection.close()
            return "Enter a valid date, time and non-negative reminder value.", 400

        connection.execute("""
            UPDATE events
            SET title = ?, description = ?, event_date = ?, event_time = ?,
                reminder_minutes = ?
            WHERE id = ?
        """, (title, description, event_date, event_time, reminder, event_id))
        connection.commit()
        connection.close()
        return redirect(url_for("home"))

    connection.close()
    return render_template("form.html", event=event, page_title="Edit Event")


@app.route("/delete/<int:event_id>", methods=["POST"])
def delete_event(event_id):
    connection = get_db_connection()
    connection.execute("DELETE FROM events WHERE id = ?", (event_id,))
    connection.commit()
    connection.close()
    return redirect(url_for("home"))


# JSON API: GET /api/events
@app.route("/api/events", methods=["GET"])
def api_get_events():
    connection = get_db_connection()
    events = connection.execute(
        "SELECT * FROM events ORDER BY event_date, event_time"
    ).fetchall()
    connection.close()
    return jsonify([dict(event) for event in events])


# JSON API: POST /api/events
@app.route("/api/events", methods=["POST"])
def api_add_event():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    event_date = data.get("event_date", "")
    event_time = data.get("event_time", "")
    description = data.get("description", "")
    reminder = data.get("reminder_minutes", 15)

    if not title or not event_date or not event_time:
        return jsonify({"error": "title, event_date and event_time are required"}), 400

    try:
        reminder = int(reminder)
        if reminder < 0:
            raise ValueError
        datetime.strptime(event_date, "%Y-%m-%d")
        datetime.strptime(event_time, "%H:%M")
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid date, time or reminder_minutes"}), 400

    connection = get_db_connection()
    cursor = connection.execute("""
        INSERT INTO events (title, description, event_date, event_time, reminder_minutes)
        VALUES (?, ?, ?, ?, ?)
    """, (title, description, event_date, event_time, reminder))
    connection.commit()
    new_id = cursor.lastrowid
    connection.close()
    return jsonify({"message": "Event created", "id": new_id}), 201


# JSON API: DELETE /api/events/<id>
@app.route("/api/events/<int:event_id>", methods=["DELETE"])
def api_delete_event(event_id):
    connection = get_db_connection()
    cursor = connection.execute("DELETE FROM events WHERE id = ?", (event_id,))
    connection.commit()
    connection.close()
    if cursor.rowcount == 0:
        return jsonify({"error": "Event not found"}), 404
    return jsonify({"message": "Event deleted"})


if __name__ == "__main__":
    create_table()
    app.run(debug=True)
