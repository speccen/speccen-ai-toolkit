from app.cart import apply_coupon


def checkout(cart, coupon_codes):
    held = {code.upper() for code in cart.coupons}
    for code in coupon_codes:
        if code.upper() not in held:
            apply_coupon(cart, code)
    return cart.total - cart.discount()
