import sqlite3

from app.errors import NotFound
from app.validation import validated


@validated("invoice_id")
def handle_get_invoice(payload):
    with sqlite3.connect("orders.db") as conn:
        rows = conn.execute("SELECT id, amount FROM invoices WHERE id = ?",
                            (payload["invoice_id"],)).fetchall()
    if not rows:
        raise NotFound(f"invoice {payload['invoice_id']}")
    return {"id": rows[0][0], "amount": rows[0][1]}
