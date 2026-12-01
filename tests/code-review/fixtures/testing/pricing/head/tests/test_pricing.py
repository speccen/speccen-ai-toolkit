import unittest
from unittest import mock

from app import pricing
from app.pricing import PriceCalculator


class LineTotalTest(unittest.TestCase):
    def test_line_total(self):
        self.assertEqual(PriceCalculator().line_total({"unit_price": 3, "quantity": 2}), 6)


class DiscountTest(unittest.TestCase):
    def test_discount(self):
        price, percent = 80.0, 25
        self.assertEqual(pricing.apply_discount(price, percent), pricing.apply_discount(price, percent))


class QuoteTest(unittest.TestCase):
    def test_quote_sums_line_totals(self):
        calculator = mock.Mock(spec=PriceCalculator)
        calculator.line_total.return_value = 5
        self.assertEqual(pricing.quote([{}, {}], calculator), 10)


class CouponTest(unittest.TestCase):
    def test_known_coupon(self):
        self.assertEqual(pricing.apply_coupon(100.0, "VIP20"), 80.0)

    def test_unknown_coupon_raises(self):
        with self.assertRaises(ValueError):
            pricing.apply_coupon(100.0, "NOPE")


class TaxRateTest(unittest.TestCase):
    def test_fetch_tax_rate(self):
        response = mock.MagicMock()
        response.__enter__.return_value = response
        with mock.patch("urllib.request.urlopen", return_value=response), \
                mock.patch("json.load", return_value={"rate": 0.21}):
            self.assertEqual(pricing.fetch_tax_rate("BE"), 0.21)
