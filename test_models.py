import unittest
from models import SearchRequest, Passage
from pydantic import ValidationError


class SchemaTests(unittest.TestCase):
    def test_question(self):
        for question in (" ", "a" * 501):
            with self.assertRaises(ValidationError):
                SearchRequest(question=question, pages=["ok"])

    def test_pages(self):
        for pages in ([], ["a"] * 81, [3]):
            with self.assertRaises(ValidationError):
                SearchRequest(question="test", pages=pages)

    def test_valid(self):
        self.assertEqual(SearchRequest(question=" test ", pages=["ok"]).question, "test")
        self.assertEqual(Passage(page=1, text="ok").page, 1)
