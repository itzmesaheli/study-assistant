"""Command line tool to view and manage saved summaries."""
import sqlite3
import sys

from src.database import db

USAGE = """Usage:
  python -m src.history list
  python -m src.history show <summary_id>
  python -m src.history edit <summary_id> "new summary text"
  python -m src.history delete <note_id>"""


def main():
    args = sys.argv[1:]
    if not args:
        print(USAGE)
        return 1
    command = args[0]

    try:
        conn = db.connect()
        if command == "list" and len(args) == 1:
            rows = db.list_summaries(conn)
            if not rows:
                print("No saved summaries yet.")
                return 0
            print(f"{'ID':<4} {'NOTE':<5} {'FILE':<20} {'MODEL':<20} CREATED")
            for row in rows:
                print(f"{row['id']:<4} {row['note_id']:<5} {row['filename']:<20} "
                      f"{row['model']:<20} {row['created_at']}")
            return 0

        if command in ("show", "edit", "delete") and len(args) >= 2 and args[1].isdecimal():
            number = int(args[1])
            if command == "show" and len(args) == 2:
                row = db.get_summary(conn, number)
                if row is None:
                    print(f"Error: no summary with id {number}.")
                    return 1
                print(f"Summary {row['id']} for {row['filename']} ({row['created_at']})")
                print(row["summary"])
                return 0
            if command == "edit" and len(args) == 3 and args[2].strip():
                if db.update_summary(conn, number, args[2].strip()):
                    print(f"Updated summary {number}.")
                    return 0
                print(f"Error: no summary with id {number}.")
                return 1
            if command == "delete" and len(args) == 2:
                if db.delete_note(conn, number):
                    print(f"Deleted note {number} and its summaries.")
                    return 0
                print(f"Error: no note with id {number}.")
                return 1
    except sqlite3.Error as error:
        print(f"Database error: {error}")
        return 1

    print(USAGE)
    return 1


if __name__ == "__main__":
    sys.exit(main())
