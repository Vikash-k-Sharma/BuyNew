import mimetypes
from urllib.parse import urlparse

import frappe
from frappe.utils import cint

from .common import (
    maxProductImageSize,
    productDisplayFields,
    productImageTypes,
    productsCacheKey,
    productsCacheTtl,
    _get_product_image_url,
    _get_user_cart_quantities,
)


@frappe.whitelist(allow_guest=True)
def get_products():
    products = frappe.cache.get_value(productsCacheKey)

    if products is None:
        meta = frappe.get_meta("Products")

        fields = ["name"] + [
            field for field in productDisplayFields
            if meta.has_field(field)
        ]

        products = frappe.get_all(
            "Products",
            fields=fields,
            limit_page_length=100,
            order_by="creation desc"
        )

        frappe.cache.set_value(
            productsCacheKey,
            [dict(product) for product in products],
            expires_in_sec=productsCacheTtl,
        )

    # Keep user-specific cart quantities and image URLs out of the shared cache.
    products = [frappe._dict(product) for product in products]

    cartQuantities = _get_user_cart_quantities()

    for product in products:
        for field in productDisplayFields:
            product.setdefault(field, None)

        product.product_image = _get_product_image_url(
            product.name, product.product_image
        )

        product["cart_quantity"] = cartQuantities.get(product.name, 0)

    return products


@frappe.whitelist(allow_guest=True)
def get_product_image(productName=None, **kwargs):
    """Serve the current image attached to a public catalog product."""

    productName = productName or kwargs.get("product_name")

    products = frappe.qb.DocType("Products")
    files = frappe.qb.DocType("File")

    productRows = (
        frappe.qb.from_(products)
        .left_join(files)
        .on(files.file_url == products.product_image)
        .select(
            products.name.as_("product_name"),
            products.product_image,
            files.name.as_("file_name"),
            files.is_private.as_("file_is_private"),
        )
        .where(products.name == productName)
        .run(as_dict=True)
    )

    if not productRows:
        frappe.throw("Product not found", frappe.DoesNotExistError)

    imagePath = urlparse(productRows[0].product_image or "").path

    isPrivate = imagePath.startswith("/private/files/")
    isPublic = imagePath.startswith("/files/")

    if not (isPrivate or isPublic):
        frappe.throw("Private product image not found", frappe.PermissionError)

    imageFileRow = next(
        (
            row for row in productRows
            if row.file_name and cint(row.file_is_private) == int(isPrivate)
        ),
        None,
    )

    if not imageFileRow:
        frappe.throw("Product image file not found", frappe.DoesNotExistError)

    imageFile = frappe.get_doc("File", imageFileRow.file_name)

    contentType = mimetypes.guess_type(
        imageFile.file_name or productRows[0].product_image
    )[0]

    extension = productImageTypes.get(contentType)

    if not extension:
        frappe.throw(
            "Product image must be a supported image file",
            frappe.ValidationError,
        )

    if cint(imageFile.file_size) > maxProductImageSize:
        frappe.throw("Product image is too large", frappe.ValidationError)

    imageContent = imageFile.get_content()

    if isinstance(imageContent, str):
        imageContent = imageContent.encode("utf-8")

    if len(imageContent) > maxProductImageSize:
        frappe.throw("Product image is too large", frappe.ValidationError)

    frappe.response.update({
        "type": "download",
        "filename": f"product-image.{extension}",
        "content_type": contentType,
        "display_content_as": "inline",
        "filecontent": imageContent,
    })

    frappe.local.response_headers["Cache-Control"] = "public, max-age=300"


@frappe.whitelist(allow_guest=True)
def get_product(productName=None, **kwargs):
    productName = productName or kwargs.get("product_name")

    product = frappe.db.get_value(
        "Products",
        productName,
        ["name", *productDisplayFields],
        as_dict=True,
    )

    if not product:
        frappe.throw("Product not found")

    return {
        "name": product.name,
        "products_name": product.products_name,
        "products_code": product.products_code,
        "brand": product.brand,
        "category": product.category,
        "description": product.description,
        "short_description": product.short_description,
        "product_image": _get_product_image_url(
            product.name, product.product_image
        ),
        "selling_price": product.selling_price,
        "mrp": product.mrp,
        "discount_percentage": product.discount_percentage,
        "stock_quantity": product.stock_quantity,
        "stock_status": product.stock_status,
        "cart_quantity": _get_user_cart_quantities().get(product.name, 0)
    }
