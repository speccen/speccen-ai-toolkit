"""Pricing rules."""
import json
import urllib.request

COUPONS = {"WELCOME10": 10, "VIP20": 20}
MAX_DISCOUNT = 50


class PriceCalculator:
    def line_total(self, item):
        return item["unit_price"] * item["quantity"]


def apply_discount(price, percent):
    percent = min(percent, MAX_DISCOUNT)
    return round(price * (100 - percent) / 100, 2)


def apply_coupon(price, code):
    if code not in COUPONS:
        raise ValueError(f"unknown coupon {code}")
    return apply_discount(price, COUPONS[code])


def quote(items, calculator=None):
    calculator = calculator or PriceCalculator()
    return sum(calculator.line_total(item) for item in items)


def currency_label(code):
    return code.upper()


def fetch_tax_rate(country):
    with urllib.request.urlopen(f"https://tax.example/{country}", timeout=5) as resp:
        return json.load(resp)["rate"]
