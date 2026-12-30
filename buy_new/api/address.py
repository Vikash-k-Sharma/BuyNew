import frappe

from .common import addressDoctype, check_cart_user, _save_customer_address


@frappe.whitelist(methods=["GET"])
def get_my_address():
    """Return the saved delivery address of the currently logged-in customer."""

    user = check_cart_user()

    if not frappe.db.exists("DocType", addressDoctype):
        frappe.throw(
            f'{addressDoctype} DocType does not exist. Please create it first.',
            frappe.DoesNotExistError,
        )

    rows = frappe.get_all(
        addressDoctype,
        filters={"user": user},
        fields=[
            "name",
            "customer_name",
            "phone",
            "address",
            "city",
            "state",
            "pincode",
        ],
        order_by="modified desc",
        limit_page_length=1,
    )

    return rows[0] if rows else None


@frappe.whitelist(methods=["POST"])
def save_my_address(customerName, phone, address, city, state, pincode):
    """Save or update the current customer's own delivery address."""

    user = check_cart_user()

    savedAddress = _save_customer_address(
        user, customerName, phone, address, city, state, pincode
    )

    return {
        "success": True,
        "message": "Address saved successfully.",
        "address": savedAddress,
    }
