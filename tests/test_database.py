import sqlite3
import unittest

from src.database import db


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.conn = db.connect(":memory:")
        self.addCleanup(self.conn.close)

    def test_create_and_read(self):
        note_id = db.add_note(self.conn, "a.txt", 10)
        summary_id = db.add_summary(self.conn, note_id, "model", "- point")
        row = db.get_summary(self.conn, summary_id)
        self.assertEqual((row["filename"], row["summary"]), ("a.txt", "- point"))
        self.assertEqual(len(db.list_summaries(self.conn)), 1)

    def test_same_file_reuses_note(self):
        first = db.add_note(self.conn, "a.txt", 10)
        second = db.add_note(self.conn, "a.txt", 12)
        self.assertEqual(first, second)
        count = self.conn.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
        self.assertEqual(count, 1)

    def test_update(self):
        note_id = db.add_note(self.conn, "a.txt", 10)
        summary_id = db.add_summary(self.conn, note_id, "m", "old")
        self.assertTrue(db.update_summary(self.conn, summary_id, "new"))
        self.assertEqual(db.get_summary(self.conn, summary_id)["summary"], "new")

    def test_update_missing_id(self):
        self.assertFalse(db.update_summary(self.conn, 99, "x"))

    def test_delete_removes_summaries_too(self):
        note_id = db.add_note(self.conn, "a.txt", 10)
        db.add_summary(self.conn, note_id, "m", "one")
        db.add_summary(self.conn, note_id, "m", "two")
        self.assertTrue(db.delete_note(self.conn, note_id))
        self.assertEqual(db.list_summaries(self.conn), [])

    def test_delete_missing_note(self):
        self.assertFalse(db.delete_note(self.conn, 99))

    def test_summary_needs_a_real_note(self):
        with self.assertRaises(sqlite3.IntegrityError):
            db.add_summary(self.conn, 99, "m", "text")


if __name__ == "__main__":
    unittest.main()
