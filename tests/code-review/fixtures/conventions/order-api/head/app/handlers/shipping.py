from app import repo
from app.errors import NotFound


def handle_get_shipment(payload):
    rows = repo.query("SELECT id, status FROM shipments WHERE order_id = ?", payload["order_id"])
    if not rows:
        raise NotFound(f"shipment for order {payload['order_id']}")
    return {"id": rows[0][0], "status": rows[0][1]}
