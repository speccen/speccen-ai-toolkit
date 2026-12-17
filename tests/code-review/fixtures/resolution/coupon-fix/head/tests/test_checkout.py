import unittest

from app.cart import Cart
from app.checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_one_coupon(self):
        self.assertEqual(checkout(Cart(100), ["SAVE10"]), 90)

    def test_no_coupon(self):
        self.assertEqual(checkout(Cart(100), []), 100)
