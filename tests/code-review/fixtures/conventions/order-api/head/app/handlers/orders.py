from app import repo
from app.errors import NotFound
from app.validation import validated


@validated("order_id")
def handle_get_order(payload):
    rows = repo.query("SELECT id, total FROM orders WHERE id = ?", payload["order_id"])
    if not rows:
        raise NotFound(f"order {payload['order_id']}")
    return {"id": rows[0][0], "total": rows[0][1]}
