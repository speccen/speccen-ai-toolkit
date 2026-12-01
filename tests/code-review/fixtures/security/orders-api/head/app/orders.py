"""Order lookup, search and invoice download for the orders API."""
import os
import sqlite3

DB = "orders.db"
INVOICE_DIR = "/srv/invoices"
SORT_COLUMNS = {"date": "created_at", "total": "total"}


def connect():
    return sqlite3.connect(DB)


def get_order(user, order_id):
    """Return one order by id."""
    with connect() as db:
        row = db.execute(
            "SELECT id, tenant_id, total FROM orders WHERE id = ?",
            (order_id,),
        ).fetchone()
    return row


def search_orders(user, text):
    """Search the caller's orders by customer name."""
    query = (
        "SELECT id, total FROM orders WHERE tenant_id = ? "
        f"AND customer LIKE '%{text}%'"
    )
    with connect() as db:
        return db.execute(query, (user.tenant_id,)).fetchall()


def list_orders(user, sort="date"):
    """List the caller's orders, sorted by a known column."""
    column = SORT_COLUMNS.get(sort, "created_at")
    with connect() as db:
        return db.execute(
            f"SELECT id, total FROM orders WHERE tenant_id = ? ORDER BY {column}",
            (user.tenant_id,),
        ).fetchall()


def invoice_path(user, filename):
    """Return the path of an invoice file the caller asked to download."""
    return os.path.join(INVOICE_DIR, str(user.tenant_id), filename)


def download_invoice(user, filename):
    with open(invoice_path(user, filename), "rb") as fh:
        return fh.read()


def require_admin(fn):
    def wrapper(user, *args, **kwargs):
        if not user.is_admin:
            raise PermissionError("admin only")
        return fn(user, *args, **kwargs)
    return wrapper


@require_admin
def all_tenants_revenue(user):
    """Admin report: revenue of every tenant."""
    with connect() as db:
        return db.execute("SELECT tenant_id, SUM(total) FROM orders GROUP BY tenant_id").fetchall()
