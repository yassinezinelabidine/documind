import json
import unittest
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from app import app
from rag import generate

HITS = [dict(name="test.pdf", page=3, content="The code is SKY42.", score=0.8)]


def reply(source, quote):
    data = dict(answer="SKY42", evidence=[dict(source=source, quote=quote)])
    return httpx.Response(200, request=httpx.Request("POST", "http://localhost"),
                          json={"message": {"content": json.dumps(data)}})


class RagTests(unittest.TestCase):
    def test_endpoint(self):
        client = TestClient(app, base_url="http://127.0.0.1")
        with patch("app.search_library", return_value=HITS), patch("rag.httpx.post", return_value=reply(1, "The code is SKY42.")):
            result = client.post("/library/ask", headers={"X-DocuMind":"local"},
                                 json={"question":"Which code?"}).json()
        self.assertEqual(result["answer"], "SKY42")
        self.assertEqual(result["sources"][0]["page"], 3)

    def test_invalid_evidence(self):
        for response in [reply(2, "The code is SKY42."), reply(1, "The code is FAKE."),
                         reply(1, "S"), reply(1, "  The code  ")]:
            with patch("rag.httpx.post", return_value=response):
                self.assertIsNone(generate("code?", HITS)["answer"])

    def test_unavailable(self):
        with patch("rag.httpx.post", side_effect=httpx.ConnectError("offline")):
            self.assertEqual(generate("code?", HITS)["sources"], HITS)

    def test_empty_library(self):
        with patch("rag.httpx.post") as post:
            self.assertIsNone(generate("code?", [])["answer"])
            post.assert_not_called()
