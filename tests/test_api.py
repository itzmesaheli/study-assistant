import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    from fastapi.testclient import TestClient
    from src.backend import app as backend
except ImportError:  # fastapi is not installed
    TestClient = None

from src.ai.summarizer import SummaryError


@unittest.skipIf(TestClient is None, "run: pip install -r requirements.txt")
class TestApi(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patcher = mock.patch.object(backend, "DB_PATH", str(Path(folder.name) / "test.db"))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.client = TestClient(backend.app)

    def create(self, name="a.txt", text="- point"):
        return self.client.post("/summaries", json={"filename": name, "summary": text})

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_create_then_read(self):
        created = self.create()
        self.assertEqual(created.status_code, 201)
        found = self.client.get(f"/summaries/{created.json()['id']}")
        self.assertEqual(found.json()["summary"], "- point")
        self.assertEqual(len(self.client.get("/summaries").json()), 1)
        self.assertEqual(self.client.get("/notes").json()[0]["filename"], "a.txt")

    def test_update(self):
        summary_id = self.create().json()["id"]
        result = self.client.put(f"/summaries/{summary_id}", json={"summary": "new"})
        self.assertEqual(result.json()["summary"], "new")

    def test_delete_removes_summaries(self):
        created = self.create().json()
        self.assertEqual(self.client.delete(f"/notes/{created['note_id']}").status_code, 200)
        self.assertEqual(self.client.get("/summaries").json(), [])

    def test_missing_records_give_404(self):
        self.assertEqual(self.client.get("/summaries/99").status_code, 404)
        self.assertEqual(self.client.put("/summaries/99", json={"summary": "x"}).status_code, 404)
        self.assertEqual(self.client.delete("/notes/99").status_code, 404)

    def test_invalid_requests_give_422(self):
        self.assertEqual(self.client.post("/summaries", json={"filename": "", "summary": "x"}).status_code, 422)
        self.assertEqual(self.client.post("/summaries", json={"filename": "a.txt"}).status_code, 422)
        self.assertEqual(self.client.get("/summaries/abc").status_code, 422)
        self.assertEqual(self.client.post("/summarize", json={"filename": "a.txt", "text": ""}).status_code, 422)

    def test_summarize_saves_ai_result(self):
        with mock.patch.object(backend, "load_settings", return_value=("key", "model")), \
             mock.patch.object(backend, "summarize", return_value="- ai point"):
            result = self.client.post("/summarize", json={"filename": "a.txt", "text": "A process is a program."})
        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.json()["summary"], "- ai point")
        self.assertEqual(len(self.client.get("/summaries").json()), 1)

    def test_summarize_without_key(self):
        with mock.patch.object(backend, "load_settings", return_value=("", "model")):
            result = self.client.post("/summarize", json={"filename": "a.txt", "text": "text"})
        self.assertEqual(result.status_code, 503)

    def test_summarize_ai_failure_saves_nothing(self):
        with mock.patch.object(backend, "load_settings", return_value=("key", "model")), \
             mock.patch.object(backend, "summarize", side_effect=SummaryError("busy")):
            result = self.client.post("/summarize", json={"filename": "a.txt", "text": "text"})
        self.assertEqual(result.status_code, 502)
        self.assertEqual(self.client.get("/summaries").json(), [])


if __name__ == "__main__":
    unittest.main()
