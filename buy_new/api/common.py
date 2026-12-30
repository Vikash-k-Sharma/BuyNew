import io
import re
from urllib.parse import quote, urlparse

import frappe
from PIL import Image
from frappe.utils import cint


productDisplayFields = (
    "products_name",
    "products_code",
    "brand",
    "category",
    "description",
    "short_description",
    "product_image",
    "selling_price",
    "mrp",
    "discount_percentage",
    "stock_quantity",
    "stock_status",
)


cartDoctype = "BuyNew Cart Item"


addressDoctype = "BuyNew Address"


customerRole = "BuyNew Customer"


productsCacheKey = "buy_new:products:v1"


productsCacheTtl = 10


maxProfileImageSize = 5 * 1024 * 1024


maxProductImageSize = 8 * 1024 * 1024


profileImageExtensions = {
    "JPEG": "jpg",
    "PNG": "png",
    "GIF": "gif",
}


productImageTypes = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
    "image/gif": "gif",
    "image/avif": "avif",
}


def _read_profile_image_upload():
    uploadedFile = frappe.request.files.get("file")

    if not uploadedFile:
        frappe.throw("Please choose a profile image to upload")

    content = uploadedFile.stream.read(maxProfileImageSize + 1)

    if not content:
        frappe.throw("The selected image is empty")

    if len(content) > maxProfileImageSize:
        frappe.throw("Profile image must be 5 MB or smaller")

    try:
        with Image.open(io.BytesIO(content)) as image:
            imageFormat = image.format
            imageWidth, imageHeight = image.size
            image.verify()
    except Exception:
        frappe.throw("Please upload a valid JPG, PNG or GIF image")

    extension = profileImageExtensions.get(imageFormat)

    if not extension:
        frappe.throw("Only JPG, PNG and GIF images are allowed")

    if imageWidth * imageHeight > 20_000_000:
        frappe.throw("Image dimensions are too large")

    return content, extension


def _get_product_image_url(productName, imageUrl):
    """Route private catalog images through the public product image endpoint."""
    if urlparse(imageUrl or "").path.startswith("/private/files/"):
        return (
            "/api/method/buy_new.api.get_product_image"
            f"?product_name={quote(productName, safe='')}"
        )

    return imageUrl


def _get_user_cart_quantities():
    user = frappe.session.user

    if not user or user == "Guest":
        return {}

    return {
        item.product: cint(item.quantity)
        for item in frappe.get_all(
            cartDoctype,
            filters={"user": user},
            fields=["product", "quantity"]
        )
    }


def check_cart_user():
    user = frappe.session.user

    if not user or user == "Guest":
        frappe.throw(
            "Please login to continue",
            frappe.PermissionError
        )

    return user


def _get_customer_address_values(
    customerName, phone, address, city, state, pincode
):
    """Clean and validate a customer's delivery address."""

    values = {
        "customer_name": (customerName or "").strip(),
        "phone": re.sub(r"\s+", "", str(phone or "")),
        "address": (address or "").strip(),
        "city": (city or "").strip(),
        "state": (state or "").strip(),
        "pincode": re.sub(r"\s+", "", str(pincode or "")),
    }

    if not all(values.values()):
        frappe.throw("Please fill all delivery address details")

    if not re.fullmatch(r"[0-9]{10}", values["phone"]):
        frappe.throw("Please enter a valid 10 digit phone number")

    if not re.fullmatch(r"[0-9]{6}", values["pincode"]):
        frappe.throw("Please enter a valid 6 digit pincode")

    return values


def _save_customer_address(
    user, customerName, phone, address, city, state, pincode
):
    """Create or update only the address owned by the supplied session user."""

    if not user or user == "Guest":
        frappe.throw("Please login first", frappe.PermissionError)

    if not frappe.db.exists("DocType", addressDoctype):
        frappe.throw(
            f'{addressDoctype} DocType does not exist. Please create it first.',
            frappe.DoesNotExistError,
        )

    values = _get_customer_address_values(
        customerName, phone, address, city, state, pincode
    )

    # Always search by the authenticated user's ID; never accept a user ID
    # from the browser for address ownership.
    existingRows = frappe.get_all(
        addressDoctype,
        filters={"user": user},
        fields=["name"],
        order_by="modified desc",
        limit_page_length=1,
    )

    if existingRows:
        addressDoc = frappe.get_doc(addressDoctype, existingRows[0].name)

        if addressDoc.user != user:
            frappe.throw("Address not found", frappe.PermissionError)

        addressDoc.update(values)
        addressDoc.save(ignore_permissions=True)

    else:
        addressDoc = frappe.get_doc({
            "doctype": addressDoctype,
            "user": user,
            **values,
        })

        addressDoc.insert(ignore_permissions=True)

    return {
        "name": addressDoc.name,
        "customer_name": addressDoc.customer_name,
        "phone": addressDoc.phone,
        "address": addressDoc.address,
        "city": addressDoc.city,
        "state": addressDoc.state,
        "pincode": addressDoc.pincode,
    }
