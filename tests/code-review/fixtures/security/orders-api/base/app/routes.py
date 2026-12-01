"""HTTP routes. Every route runs after the session middleware sets request.user."""
from app import orders


def order_detail(request, order_id):
    return orders.get_order(request.user, int(order_id))
