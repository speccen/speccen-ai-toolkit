from app.cart import apply_coupon


def checkout(cart, codes):
    for code in codes:
        apply_coupon(cart, code)
    return cart.total - cart.discount()
