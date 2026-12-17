COUPONS = {"SAVE10": 10, "WELCOME5": 5}


class UnknownCoupon(Exception):
    pass


class Cart:
    def __init__(self, total):
        self.total = total
        self.coupons = []

    def add_coupon(self, code):
        if code not in self.coupons:
            self.coupons.append(code)

    def discount(self):
        return sum(COUPONS[code.upper()] for code in self.coupons)


def apply_coupon(cart, code):
    if code.upper() not in COUPONS:
        raise UnknownCoupon()
    cart.add_coupon(code)
