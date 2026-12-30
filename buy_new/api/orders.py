import hashlib
import hmac

import frappe

from .common import _get_product_image_url, check_cart_user


@frappe.whitelist(methods=["GET"])
def get_my_orders():

    # Step 1: Get logged-in user
    user = check_cart_user()

    # Step 2: Fetch user's orders
    orders = frappe.get_all(
        "BuyNew Order",

        filters={
            "customer": user
        },

        fields=[
            "name",
            "customer",
            "creation",
            "order_status",
            "payment_status",
            "payment_method",
            "customer_name",
            "email",
            "phone",
            "address",
            "city",
            "state",
            "pincode",
            "subtotal",
            "delivery_charge",
            "grand_total"
        ],

        order_by="creation desc"
    )

    if not orders:
        return []

    order_names = [order.name for order in orders]
    items = frappe.get_all(
        "BuyNew Order Item",
        filters={"parent": ["in", order_names], "parenttype": "BuyNew Order"},
        fields=[
            "name",
            "parent",
            "product",
            "product_name",
            "product_image",
            "selling_price",
            "quantity",
            "amount",
            "idx",
        ],
        order_by="parent asc, idx asc",
    )

    items_by_order = {name: [] for name in order_names}
    for item in items:
        item.product_image = _get_product_image_url(
            item.product, item.product_image
        )
        items_by_order[item.parent].append(item)

    for order in orders:
        # Older orders may have the login name saved in `email` instead of
        # the linked User's email address. Resolve that stored user reference.
        if not order.email or order.email == order.customer or order.email == "Administrator":
            order.email = frappe.db.get_value("User", order.customer, "email") or ""
        order.items = items_by_order[order.name]

    # Return saved order fields and child rows for the authenticated customer.
    return orders


@frappe.whitelist(methods=["GET"])
def get_order_success(order_id, order_token=None):
    """Return a minimal success summary after verifying order access."""
    if not order_id:
        frappe.throw("Order not found", frappe.DoesNotExistError)

    order = frappe.db.get_value(
        "BuyNew Order",
        order_id,
        ["name", "customer", "payment_method", "payment_status", "grand_total"],
        as_dict=True,
    )
    if not order:
        frappe.throw("Order not found", frappe.DoesNotExistError)

    authorized = (
        frappe.session.user != "Guest"
        and order.customer == frappe.session.user
    )

    if frappe.session.user == "Guest" and order_token:
        saved_token_hash = frappe.cache.get_value(
            f"buy_new_order_token:{order.name}"
        )
        supplied_token_hash = hashlib.sha256(order_token.encode()).hexdigest()
        authorized = bool(
            saved_token_hash
            and hmac.compare_digest(saved_token_hash, supplied_token_hash)
        )

    if not authorized:
        frappe.throw("You are not authorized to view this order", frappe.PermissionError)

    return {
        "order_id": order.name,
        "payment_method": order.payment_method,
        "payment_status": order.payment_status,
        "grand_total": order.grand_total,
    }
