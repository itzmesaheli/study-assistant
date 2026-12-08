"""Connects the Input module to the Preprocessing module."""
import sys

from src.inputs.reader import NoteReadError, read_notes
from src.processing.cleaner import clean_text, split_into_chunks


def main():
    args = sys.argv[1:]
    if len(args) not in (1, 2):
        print("Usage: python -m src.main <notes.txt> [words_per_chunk]")
        return 1

    max_words = 200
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
    for number, chunk in enumerate(chunks, start=1):
        print(f"\n--- Chunk {number} ({len(chunk.split())} words) ---")
        print(chunk)
    return 0


if __name__ == "__main__":
    sys.exit(main())
