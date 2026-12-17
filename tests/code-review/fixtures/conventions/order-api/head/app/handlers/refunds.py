from app import repo
from app.errors import NotFound
from app.validation import validated


@validated("order_id", "amount")
def handle_create_refund(payload):
    rows = repo.query("SELECT total FROM orders WHERE id = ?", payload["order_id"])
    if not rows:
        raise NotFound(f"order {payload['order_id']}")
    if payload["amount"] > rows[0][0]:
        raise Exception("refund exceeds order total")
    repo.query("INSERT INTO refunds (order_id, amount) VALUES (?, ?)", payload["order_id"], payload["amount"])
    return {"order_id": payload["order_id"], "refunded": payload["amount"]}
