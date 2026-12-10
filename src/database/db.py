"""Database module: stores notes and their AI summaries in SQLite."""
import sqlite3
from datetime import datetime
from pathlib import Path

DEFAULT_DB = "data/study_assistant.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    filename    TEXT NOT NULL UNIQUE,
    word_count  INTEGER NOT NULL,
    created_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS summaries (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    note_id     INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
    model       TEXT NOT NULL,
    summary     TEXT NOT NULL,
    created_at  TEXT NOT NULL
);
"""


def connect(path=DEFAULT_DB):
    """Open the database (creating the file and tables if needed)."""
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")  # needed for ON DELETE CASCADE
    conn.executescript(SCHEMA)
    return conn


def _now():
    return datetime.now().isoformat(timespec="seconds")


# CREATE
def add_note(conn, filename, word_count):
    """Add a note, or update its word count if the file name already exists."""
    with conn:
        conn.execute(
            "INSERT INTO notes (filename, word_count, created_at) VALUES (?, ?, ?) "
            "ON CONFLICT(filename) DO UPDATE SET word_count = excluded.word_count",
            (filename, word_count, _now()),
        )
    return conn.execute("SELECT id FROM notes WHERE filename = ?", (filename,)).fetchone()["id"]


def add_summary(conn, note_id, model, summary):
    """Save a summary for a note and return its id."""
    with conn:
        cursor = conn.execute(
            "INSERT INTO summaries (note_id, model, summary, created_at) VALUES (?, ?, ?, ?)",
            (note_id, model, summary, _now()),
        )
    return cursor.lastrowid


# READ
def list_notes(conn):
    """Return all notes, newest first."""
    return conn.execute("SELECT id, filename, word_count, created_at FROM notes ORDER BY id DESC").fetchall()


def list_summaries(conn):
    """Return all summaries with their note file names, newest first."""
    return conn.execute(
        "SELECT s.id, s.note_id, n.filename, s.model, s.created_at, s.summary "
        "FROM summaries s JOIN notes n ON n.id = s.note_id ORDER BY s.id DESC"
    ).fetchall()


def get_summary(conn, summary_id):
    """Return one summary row, or None if it does not exist."""
    return conn.execute(
        "SELECT s.id, s.note_id, n.filename, s.model, s.created_at, s.summary "
        "FROM summaries s JOIN notes n ON n.id = s.note_id WHERE s.id = ?",
        (summary_id,),
    ).fetchone()


# UPDATE
def update_summary(conn, summary_id, new_text):
    """Change the text of a summary. Returns True if a row was changed."""
    with conn:
        cursor = conn.execute(
            "UPDATE summaries SET summary = ? WHERE id = ?", (new_text, summary_id)
        )
    return cursor.rowcount > 0


# DELETE
def delete_note(conn, note_id):
    """Delete a note and all of its summaries. Returns True if it existed."""
    with conn:
        cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    return cursor.rowcount > 0
