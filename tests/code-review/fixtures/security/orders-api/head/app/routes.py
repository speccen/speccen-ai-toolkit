"""HTTP routes. Every route runs after the session middleware sets request.user."""
from app import orders


def order_detail(request, order_id):
    return orders.get_order(request.user, int(order_id))


def order_search(request):
    return orders.search_orders(request.user, request.args.get("q", ""))


def order_list(request):
    return orders.list_orders(request.user, request.args.get("sort", "date"))


def invoice_download(request):
    return orders.download_invoice(request.user, request.args["file"])


def revenue_report(request):
    return orders.all_tenants_revenue(request.user)
