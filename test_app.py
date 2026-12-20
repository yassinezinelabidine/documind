import unittest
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
