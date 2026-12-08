import unittest

from src.processing.cleaner import clean_text, split_into_chunks


class TestCleaner(unittest.TestCase):
    def test_removes_extra_spaces_and_blank_lines(self):
        self.assertEqual(clean_text("a    b\n\n\n\tc  "), "a b\nc")

    def test_removes_bullets_but_keeps_hyphenated_words(self):
        self.assertEqual(clean_text("- first\n* second\nwell-known -5"),
                         "first\nsecond\nwell-known -5")

    def test_keeps_lines_whole(self):
        self.assertEqual(split_into_chunks("a b c\nd e f", 4), ["a b c", "d e f"])

    def test_cuts_a_very_long_line(self):
        self.assertEqual(split_into_chunks("a b c d e", 2), ["a b", "c d", "e"])

    def test_empty_text(self):
        self.assertEqual(split_into_chunks(""), [])

    def test_rejects_bad_chunk_size(self):
        with self.assertRaises(ValueError):
            split_into_chunks("a b", 0)


if __name__ == "__main__":
    unittest.main()
