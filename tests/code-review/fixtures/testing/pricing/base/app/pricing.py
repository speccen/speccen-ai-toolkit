"""Pricing rules."""


class PriceCalculator:
    def line_total(self, item):
        return item["unit_price"] * item["quantity"]
