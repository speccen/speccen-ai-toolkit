from app import repo
from app.errors import NotFound
from app.validation import validated


@validated("sku")
def handle_get_product(payload):
    rows = repo.query("SELECT sku, price FROM products WHERE sku = ?", payload["sku"])
    if not rows:
        raise NotFound(f"product {payload['sku']}")
    return {"sku": rows[0][0], "price": rows[0][1]}
