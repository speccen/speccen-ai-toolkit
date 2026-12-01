import unittest

from app.pricing import PriceCalculator


class LineTotalTest(unittest.TestCase):
    def test_line_total(self):
        self.assertEqual(PriceCalculator().line_total({"unit_price": 3, "quantity": 2}), 6)
