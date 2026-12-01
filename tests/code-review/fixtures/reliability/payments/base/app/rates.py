"""Exchange rates."""

FIXED = {"EUR": 1.0}


def rate(currency):
    return FIXED.get(currency, 1.0)
