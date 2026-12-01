"""Order lookup for the orders API."""
import sqlite3

DB = "orders.db"


def connect():
    return sqlite3.connect(DB)


def get_order(user, order_id):
    """Return one order of the caller's tenant, or None."""
    with connect() as db:
        row = db.execute(
            "SELECT id, tenant_id, total FROM orders WHERE id = ? AND tenant_id = ?",
            (order_id, user.tenant_id),
        ).fetchone()
    return row
