"""Input module: reads study notes from a TXT file."""
import sys
from pathlib import Path


class NoteReadError(Exception):
    """Raised when a notes file cannot be used."""


def read_notes(file_path):
    """Return the text of a .txt notes file, or raise NoteReadError."""
    path = Path(file_path)

    if not path.is_file():
        raise NoteReadError(f"File not found: {path}")
    if path.suffix.lower() != ".txt":
        raise NoteReadError("Unsupported file type. Only .txt works for now.")

    try:
        # utf-8-sig also removes the hidden mark some Windows editors add
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise NoteReadError("Could not read the file. Save it with UTF-8 encoding.")
    except OSError as error:
        raise NoteReadError(f"Could not open the file: {error.strerror}")

    text = text.strip()
    if not text:
        raise NoteReadError("The file is empty.")
    return text


def main():
    if len(sys.argv) != 2:
        print("Usage: python src/inputs/reader.py <notes.txt>")
        return 1

    try:
        text = read_notes(sys.argv[1])
    except NoteReadError as error:
        print(f"Error: {error}")
        return 1

    print(f"Loaded: {sys.argv[1]}")
    print(f"Lines: {len(text.splitlines())}")
    print(f"Words: {len(text.split())}")
    print("--- Preview ---")
    print(text[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
