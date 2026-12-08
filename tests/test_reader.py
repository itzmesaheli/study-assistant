import tempfile
import unittest
from pathlib import Path

from src.inputs.reader import NoteReadError, read_notes


class TestReadNotes(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def make_file(self, name, data):
        path = Path(self.folder.name) / name
        path.write_bytes(data)
        return path

    def test_reads_text(self):
        path = self.make_file("a.txt", b"  Hello notes\n")
        self.assertEqual(read_notes(path), "Hello notes")

    def test_removes_windows_bom(self):
        path = self.make_file("a.txt", "Hello".encode("utf-8-sig"))
        self.assertEqual(read_notes(path), "Hello")

    def test_missing_file(self):
        with self.assertRaises(NoteReadError):
            read_notes("no_such_file.txt")

    def test_unsupported_type(self):
        with self.assertRaises(NoteReadError):
            read_notes(self.make_file("a.docx", b"data"))

    def test_empty_file(self):
        with self.assertRaises(NoteReadError):
            read_notes(self.make_file("a.txt", b"   \n"))

    def test_wrong_encoding(self):
        with self.assertRaises(NoteReadError):
            read_notes(self.make_file("a.txt", "Hello".encode("utf-16")))


if __name__ == "__main__":
    unittest.main()
