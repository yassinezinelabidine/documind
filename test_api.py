import unittest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app import index_pages
from app import app
from engine import LIMIT


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app, base_url="http://127.0.0.1:8765")
        self.client.headers["X-DocuMind"] = "local"

    def test_home(self):
        self.assertIn("DocuMind", self.client.get("/").text)
        self.assertEqual(self.client.get("/health").json()["status"], "ok")
        self.assertIn("/search", self.client.get("/openapi.json").json()["paths"])

    def test_technologies(self):
        items = self.client.get("/about").json()["technologies"]
        self.assertEqual(self.client.get("/technologies").json(),
                         {"technologies": items, "total": len(items)})
        for number, name in enumerate(items, 1):
            self.assertEqual(self.client.get(f"/technologies/{number}").json(),
                             {"number": number, "technology": name})

    def test_query_parameters(self):
        result = self.client.get("/technologies?search=py&limit=1")
        self.assertEqual(result.json(), {"technologies": ["PyPDF"], "total": 2})
        self.assertEqual(self.client.get("/technologies?search=xyz").json(),
                         {"technologies": [], "total": 0})
        self.assertEqual(self.client.get("/technologies?limit=0").status_code, 422)

    def test_invalid_number(self):
        for number in (0, -1, 999):
            self.assertEqual(self.client.get(f"/technologies/{number}").status_code, 404)
        self.assertEqual(self.client.get("/technologies/abc").status_code, 422)

    def test_upload(self):
        r = self.client.post("/extract", content=b"bad", headers={"Content-Type": "application/pdf"})
        self.assertEqual(r.status_code, 400)

    def test_search(self):
        r = self.client.post("/search", json={"pages": ["intro", "data"], "question": "data"})
        self.assertEqual(r.json(), [{"page": 2, "text": "data"}])
        self.assertEqual(r.headers["cache-control"], "no-store")

    def test_semantic_search(self):
        index_pages.cache_clear()
        self.addCleanup(index_pages.cache_clear)
        hit = dict(page=2, text="TITLE", context="TITLE Details", score=0.6)
        with patch("app.load_model"), patch("app.embed_lines", return_value=([], [])) as embed, \
                patch("app.semantic_search", return_value=[hit]):
            for question in ("details", "تفاصيل"):
                response = self.client.post("/search/semantic", json={
                    "pages": ["", "TITLE\nDetails"], "question": question})
                self.assertEqual(response.json(), [
                    {"page": 2, "text": "TITLE Details", "score": 0.6}])
            embed.assert_called_once()

    def test_policy(self):
        self.assertEqual(self.client.post("/search", json={}).status_code, 422)
        self.assertEqual(self.client.post("/extract", content=b"x" * (LIMIT+1)).status_code, 413)
        del self.client.headers["X-DocuMind"]
        self.assertEqual(self.client.post("/search", json={}).status_code, 403)
