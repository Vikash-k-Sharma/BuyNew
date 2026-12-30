import hashlib
import secrets

import frappe

from .common import productsCacheKey, _get_product_image_url, _save_customer_address


@frappe.whitelist()
def get_checkout_data():
    if frappe.session.user == "Guest":
        frappe.throw("Please login first")

    user = frappe.session.user

    cartItems = frappe.get_all(
        "BuyNew Cart Item",
        filters={"user": user},
        fields=[
            "name",
            "product",
            "product_name",
            "product_image",
            "selling_price",
            "quantity"
        ]
    )

    items = []
    subtotal = 0

    for item in cartItems:
        price = float(item.selling_price or 0)
        quantity = int(item.quantity or 0)
        amount = price * quantity

        items.append({
            "cart_item": item.name,
            "product": item.product,
            "product_name": item.product_name,
            "product_image": _get_product_image_url(
                item.product, item.product_image
            ),
            "selling_price": price,
            "quantity": quantity,
            "amount": amount
        })

        subtotal += amount

    return {
        "items": items,
        "subtotal": subtotal,
        "delivery_charge": 0 if subtotal >= 499 else 40,
        "grand_total": subtotal + (0 if subtotal >= 499 else 40)
    }


@frappe.whitelist()
def place_order(
    customerName,
    phone,
    address,
    city,
    state,
    pincode,
    paymentMethod
):
    if frappe.session.user == "Guest":
        frappe.throw("Please login first")

    user = frappe.session.user

    allowedMethods = ["COD", "UPI", "Card", "Net Banking"]

    if paymentMethod not in allowedMethods:
        frappe.throw("Invalid payment method")

    # Save/update the signed-in customer's address before creating the order.
    # Address ownership is determined by the authenticated session user.
    savedAddress = _save_customer_address(
        user, customerName, phone, address, city, state, pincode
    )

    customerName = savedAddress["customer_name"]
    phone = savedAddress["phone"]
    address = savedAddress["address"]
    city = savedAddress["city"]
    state = savedAddress["state"]
    pincode = savedAddress["pincode"]

    cartItems = frappe.get_all(
        "BuyNew Cart Item",
        filters={"user": user},
        fields=[
            "name",
            "product",
            "product_name",
            "product_image",
            "selling_price",
            "quantity"
        ]
    )

    if not cartItems:
        frappe.throw("Your cart is empty")

    orderItems = []
    productDocs = {}
    subtotal = 0

    for item in cartItems:
        quantity = int(item.quantity or 0)
        price = float(item.selling_price or 0)

        if quantity <= 0:
            frappe.throw(f"Invalid quantity for {item.product_name}")

        product = productDocs.get(item.product)

        if product is None:
            product = productDocs[item.product] = frappe.get_doc(
                "Products", item.product
            )

        availableStock = int(product.stock_quantity or 0)

        if availableStock < quantity:
            frappe.throw(
                f"Only {availableStock} quantity available for {item.product_name}"
            )

        amount = price * quantity
        subtotal += amount

        orderItems.append({
            "product": item.product,
            "product_name": item.product_name,
            "product_image": item.product_image,
            "selling_price": price,
            "quantity": quantity,
            "amount": amount
        })

    deliveryCharge = 0 if subtotal >= 499 else 40
    grandTotal = subtotal + deliveryCharge

    # Demo payment status
    if paymentMethod == "COD":
        paymentStatus = "Pending"
    else:
        paymentStatus = "Paid (Demo)"

    order = frappe.get_doc({
        "doctype": "BuyNew Order",
        "customer": user,
        "customer_name": customerName,
        "email": frappe.db.get_value("User", user, "email") or "",
        "phone": phone,
        "address": address,
        "city": city,
        "state": state,
        "pincode": pincode,
        "payment_method": paymentMethod,
        "payment_status": paymentStatus,
        "order_status": "Confirmed",
        "subtotal": subtotal,
        "delivery_charge": deliveryCharge,
        "grand_total": grandTotal,
        "items": orderItems
    })

    order.insert(ignore_permissions=True)

    # Update product stock
    for item in cartItems:
        product = productDocs[item.product]

        product.stock_quantity = (
            int(product.stock_quantity or 0) - int(item.quantity or 0)
        )

        product.save(ignore_permissions=True)

    frappe.cache.delete_value(productsCacheKey)

    # Clear customer cart
    for item in cartItems:
        frappe.delete_doc(
            "BuyNew Cart Item",
            item.name,
            ignore_permissions=True
        )

    frappe.db.commit()

    # Keep a short-lived bearer token for secure guest access if guest checkout
    # is enabled later. Authenticated customers are authorized by ownership.
    order_token = secrets.token_urlsafe(32)
    frappe.cache.set_value(
        f"buy_new_order_token:{order.name}",
        hashlib.sha256(order_token.encode()).hexdigest(),
        expires_in_sec=60 * 60 * 24,
    )

    return {
        "success": True,
        "order_id": order.name,
        "order_token": order_token,
        "payment_method": paymentMethod,
        "payment_status": paymentStatus,
        "grand_total": grandTotal
    }
