import frappe
from frappe.utils import cint

from .common import cartDoctype, _get_product_image_url, check_cart_user


@frappe.whitelist()
def add_to_cart(product):
    user = check_cart_user()
    product = (product or "").strip()

    if not product:
        frappe.throw("Product is required")

    item = frappe.db.get_value(
        "Products",
        product,
        [
            "name",
            "stock_quantity",
            "stock_status",
            "products_name",
            "product_image",
            "selling_price",
        ],
        as_dict=True,
    )

    if not item:
        frappe.throw("Product not found")

    if (
        cint(item.stock_quantity) <= 0
        or "out of stock" in (item.stock_status or "").lower()
    ):
        frappe.throw("Out of Stock")

    existing = frappe.db.get_value(
        cartDoctype,
        {
            "user": user,
            "product": product
        },
        "name"
    )

    if existing:
        cartItem = frappe.get_doc(cartDoctype, existing)
        currentQuantity = cint(cartItem.quantity)

        if currentQuantity >= 10:
            return {
                "success": False,
                "limit_reached": True,
                "message": "You can add up to 10 of this product",
                "quantity": currentQuantity
            }

        cartItem.quantity = currentQuantity + 1
        cartItem.save(ignore_permissions=True)

    else:
        cartItem = frappe.get_doc({
            "doctype": cartDoctype,
            "user": user,
            "product": product,
            "product_name": item.products_name,
            "product_image": item.product_image,
            "selling_price": item.selling_price,
            "quantity": 1
        })

        cartItem.insert(ignore_permissions=True)

    return {
        "success": True,
        "message": "Product added to cart",
        "quantity": cartItem.quantity
    }


@frappe.whitelist()
def get_cart():
    user = check_cart_user()

    items = frappe.get_all(
        cartDoctype,
        filters={"user": user},
        fields=[
            "name",
            "user",
            "product",
            "product_name",
            "product_image",
            "selling_price",
            "quantity"
        ],
        order_by="creation desc"
    )

    for item in items:
        item.product_image = _get_product_image_url(
            item.product, item.product_image
        )

    return items


@frappe.whitelist()
def update_cart_quantity(cartItem, quantity):
    user = check_cart_user()
    quantity = cint(quantity)

    if quantity < 1 or quantity > 10:
        frappe.throw("Quantity must be between 1 and 10")

    if not cartItem:
        frappe.throw("Cart item not found")

    try:
        doc = frappe.get_doc(cartDoctype, cartItem)
    except frappe.DoesNotExistError:
        frappe.throw("Cart item not found")

    if doc.user != user:
        frappe.throw("Cart item not found")

    doc.quantity = quantity
    doc.save(ignore_permissions=True)

    return {
        "success": True,
        "message": "Cart quantity updated",
        "quantity": quantity
    }


@frappe.whitelist()
def remove_from_cart(cartItem):
    user = check_cart_user()

    if not cartItem:
        frappe.throw("Cart item is required")

    ownedItem = frappe.db.get_value(
        cartDoctype,
        {
            "name": cartItem,
            "user": user
        },
        "name"
    )

    if not ownedItem:
        frappe.throw("Cart item not found")

    frappe.delete_doc(
        cartDoctype,
        ownedItem,
        ignore_permissions=True
    )

    return {
        "success": True,
        "message": "Product removed from cart"
    }
