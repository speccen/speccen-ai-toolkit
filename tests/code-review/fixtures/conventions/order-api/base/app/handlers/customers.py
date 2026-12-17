from app import repo
from app.errors import NotFound
from app.validation import validated


@validated("customer_id")
def handle_get_customer(payload):
    rows = repo.query("SELECT id, name FROM customers WHERE id = ?", payload["customer_id"])
    if not rows:
        raise NotFound(f"customer {payload['customer_id']}")
    return {"id": rows[0][0], "name": rows[0][1]}
