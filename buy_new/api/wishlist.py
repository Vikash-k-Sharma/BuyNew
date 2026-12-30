import frappe

from .common import _get_product_image_url


@frappe.whitelist()
def add_to_wishlist(product):
    user = frappe.session.user

    if user == "Guest":
        frappe.throw("Please login first")

    if not frappe.db.exists("Products", product):
        frappe.throw("Product not found")

    existing = frappe.db.exists(
        "Wishlist Item",
        {
            "user": user,
            "product": product
        }
    )

    if existing:
        return {
            "success": True,
            "message": "Already in wishlist"
        }

    doc = frappe.get_doc({
        "doctype": "Wishlist Item",
        "user": user,
        "product": product
    })

    doc.insert(ignore_permissions=True)

    return {
        "success": True,
        "message": "Added to wishlist"
    }


@frappe.whitelist()
def get_wishlist():
    user = frappe.session.user

    if user == "Guest":
        frappe.throw("Please login first")

    wishlist = frappe.get_all(
        "Wishlist Item",
        filters={
            "user": user
        },
        fields=[
            "name",
            "product",
            "creation"
        ],
        order_by="creation desc"
    )

    productNames = list({item.product for item in wishlist if item.product})

    if not productNames:
        return []

    productsByName = {
        product.name: product
        for product in frappe.get_all(
            "Products",
            filters={"name": ["in", productNames]},
            fields=[
                "name",
                "products_name",
                "product_image",
                "selling_price",
                "mrp",
                "category",
            ],
        )
    }

    return [
        {
            "wishlist_id": item.name,
            "name": product.name,
            "products_name": product.products_name,
            "product_image": _get_product_image_url(
                product.name, product.product_image
            ),
            "selling_price": product.selling_price,
            "mrp": product.mrp,
            "category": product.category
        }
        for item in wishlist
        if (product := productsByName.get(item.product))
    ]


@frappe.whitelist()
def remove_from_wishlist(product):
    user = frappe.session.user

    if user == "Guest":
        frappe.throw("Please login first")

    wishlistId = frappe.db.get_value(
        "Wishlist Item",
        {
            "user": user,
            "product": product
        },
        "name"
    )

    if not wishlistId:
        return {
            "success": True,
            "message": "Product not found in wishlist"
        }

    frappe.delete_doc(
        "Wishlist Item",
        wishlistId,
        ignore_permissions=True
    )

    return {
        "success": True,
        "message": "Removed from wishlist"
    }
