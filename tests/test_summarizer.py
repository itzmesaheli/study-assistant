import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from src.ai.summarizer import SummaryError, summarize
from src.utils.config import load_settings


def fake_reply(text):
    data = {"candidates": [{"content": {"parts": [{"text": text}]}}]}
    return io.BytesIO(json.dumps(data).encode("utf-8"))


# These tests use fake replies, so they need no API key or internet.
@mock.patch("time.sleep")
@mock.patch("urllib.request.urlopen")
class TestSummarizer(unittest.TestCase):
    def test_returns_summary(self, urlopen, sleep):
        urlopen.return_value = fake_reply("- point")
        self.assertEqual(summarize(["notes"], "key", "model"), "- point")

    def test_combines_several_chunks(self, urlopen, sleep):
        urlopen.side_effect = [fake_reply("one"), fake_reply("two"), fake_reply("both")]
        self.assertEqual(summarize(["a", "b"], "key", "model"), "both")
        self.assertEqual(urlopen.call_count, 3)

    def test_missing_key(self, urlopen, sleep):
        with self.assertRaises(SummaryError):
            summarize(["notes"], "", "model")
        urlopen.assert_not_called()

    def test_usage_limit(self, urlopen, sleep):
        urlopen.side_effect = urllib.error.HTTPError("url", 429, "limit", None, None)
        with self.assertRaisesRegex(SummaryError, "429"):
            summarize(["notes"], "key", "model")

    def test_no_internet(self, urlopen, sleep):
        urlopen.side_effect = urllib.error.URLError("offline")
        with self.assertRaisesRegex(SummaryError, "Could not reach"):
            summarize(["notes"], "key", "model")

    def test_retries_when_busy(self, urlopen, sleep):
        busy = urllib.error.HTTPError("url", 503, "busy", None, None)
        urlopen.side_effect = [busy, fake_reply("ok")]
        self.assertEqual(summarize(["notes"], "key", "model"), "ok")

    def test_empty_reply(self, urlopen, sleep):
        urlopen.return_value = io.BytesIO(b"{}")
        with self.assertRaises(SummaryError):
            summarize(["notes"], "key", "model")


class TestSettings(unittest.TestCase):
    def test_reads_env_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ".env"
            path.write_text("AI_API_KEY=abc\n", encoding="utf-8-sig")
            self.assertEqual(load_settings(path)[0], "abc")


if __name__ == "__main__":
    unittest.main()
