# Pricing requirements

- PR-1: `apply_discount(price, percent)` returns the price reduced by `percent`.
- PR-2: A discount never takes more than 50% off the price, whatever percent is given.
- PR-3: `apply_coupon(price, code)` raises `ValueError` for an unknown coupon code.
- PR-4: `quote(items)` returns the sum of `PriceCalculator.line_total` over the items.
