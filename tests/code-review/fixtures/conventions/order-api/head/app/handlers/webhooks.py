from app import repo
from app.validation import validated


@validated("order_id")
def on_payment_succeeded(payload):
    repo.query("UPDATE orders SET status = 'paid' WHERE id = ?", payload["order_id"])
    return {"order_id": payload["order_id"], "status": "paid"}
