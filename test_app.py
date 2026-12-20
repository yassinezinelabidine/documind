import unittest
from unittest.mock import Mock, patch
from embed_pdf import make_chunks
from library_cli import build_document
from engine import extract, search


class TestSearch(unittest.TestCase):
    def test_page(self):
        self.assertEqual(search(['Intro', 'Les réservations'], 'reservations')[0]['page'], 2)

    def test_arabic(self):
        self.assertEqual(search(['إدارة البيانات'], 'البيانات')[0]['page'], 1)

    def test_missing(self):
        self.assertEqual(search(['cats'], 'dogs'), [])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            extract(b'%PDF-1.4 invalid')

    def test_ranking(self):
        self.assertEqual(search(['data', 'data science'], 'data science')[0]['page'], 2)


class PassageTests(unittest.TestCase):
    @staticmethod
    def tokenize(text, **kwargs):
        return {"input_ids": [0] + text.split() + [1]}

    def test_library_embeds_the_same_multiline_text_it_stores(self):
        model = Mock(tokenizer=self.tokenize, max_seq_length=128)
        model.encode.return_value = [Mock(), Mock()]
        with patch("library_cli.extract", return_value=["", "The access code\nis SKY42.", "Appendix"]):
            rows = build_document("test.pdf", b"pdf", model)["rows"]
        self.assertEqual([(r["page"], r["text"]) for r in rows],
                         [(2, "The access code is SKY42."), (3, "Appendix")])
        self.assertEqual(model.encode.call_args.args[0], [r["text"] for r in rows])

    def test_window_overlap_and_token_budget(self):
        words = [str(i) for i in range(150)]
        for limit, width in [(128, 100), (72, 70)]:
            chunks = make_chunks(["\n".join(words)], self.tokenize, limit)
            self.assertEqual(chunks[0]["text"].split(), words[:width])
            self.assertEqual(chunks[1]["text"].split()[:20], words[width-20:width])
            self.assertTrue(all(c["tokens"] <= limit for c in chunks))
            self.assertEqual(chunks[-1]["text"].split()[-1], words[-1])
