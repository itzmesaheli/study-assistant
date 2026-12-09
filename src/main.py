"""Connects the Input, Preprocessing, AI and Database modules."""
import sqlite3
import sys
from pathlib import Path

from src.ai.summarizer import SummaryError, summarize
from src.database import db
from src.inputs.reader import NoteReadError, read_notes
from src.processing.cleaner import clean_text, split_into_chunks
from src.utils.config import load_settings


def main():
    args = sys.argv[1:]
    want_summary = "--summary" in args
    args = [arg for arg in args if arg != "--summary"]
    if len(args) not in (1, 2):
        print("Usage: python -m src.main <notes.txt> [words_per_chunk] [--summary]")
        return 1

    # bigger chunks for the summary mean fewer AI requests
    max_words = 1500 if want_summary else 200
    if len(args) == 2:
        if not args[1].isdecimal() or int(args[1]) < 1:
            print("Error: words_per_chunk must be a whole number above 0.")
            return 1
        max_words = int(args[1])

    try:
        raw = read_notes(args[0])
    except NoteReadError as error:
        print(f"Error: {error}")
        return 1

    cleaned = clean_text(raw)
    chunks = split_into_chunks(cleaned, max_words)
    if not chunks:
        print("Error: No text left after cleaning.")
        return 1

    print(f"Words read: {len(raw.split())}")
    print(f"Words after cleaning: {len(cleaned.split())}")
    print(f"Chunks: {len(chunks)} (up to {max_words} words each)")
    if not want_summary:
        for number, chunk in enumerate(chunks, start=1):
            print(f"\n--- Chunk {number} ({len(chunk.split())} words) ---")
            print(chunk)
    else:
        api_key, model = load_settings()
        try:
            summary = summarize(chunks, api_key, model)
        except SummaryError as error:
            print(f"Error: {error}")
            return 1
        print("\n=== AI Summary ===")
        print(summary)
        try:
            conn = db.connect()
            note_id = db.add_note(conn, Path(args[0]).name, len(raw.split()))
            summary_id = db.add_summary(conn, note_id, model, summary)
            print(f"\nSaved to database (summary id {summary_id}).")
        except sqlite3.Error as error:
            print(f"\nWarning: could not save to the database ({error}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
