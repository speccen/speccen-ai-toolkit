"""Order intake."""
import sqlite3

from app import bus

DB = "orders.db"


def connect():
    return sqlite3.connect(DB)


def create_order(customer_id, product_code, quantity):
    if quantity < 0:
        raise ValueError("quantity")
    with connect() as db:
        cur = db.execute(
            "INSERT INTO orders (customer_id, product_code, quantity, status) VALUES (?, ?, ?, 'open')",
            (customer_id, product_code, quantity),
        )
    return cur.lastrowid


def _set_status(order_id, status):
    with connect() as db:
        db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))


def cancel_order(order_id):
    _set_status(order_id, "cancelled")
    bus.publish("order.cancelled", {"id": order_id})


def delete_order(order_id):
    with connect() as db:
        db.execute("DELETE FROM orders WHERE id = ?", (order_id,))
