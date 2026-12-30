from urllib.parse import quote, urlparse

import frappe
import requests


adImageHost = "rukminim2.flixcart.com"


maxAdImageBytes = 8 * 1024 * 1024


allowedAdImageTypes = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/gif",
    "image/avif"
}


@frappe.whitelist(allow_guest=True)
def get_ads():
    ads = frappe.get_all(
        "Ad Img",
        fields=["name", "ad_img"],
        order_by="creation asc",
        page_length=100
    )

    frappe.local.response_headers["Cache-Control"] = "public, max-age=300"

    for ad in ads:
        imageUrl = ad.ad_img or ""

        if urlparse(imageUrl).hostname == adImageHost:
            ad.ad_img = (
                f"/api/method/buy_new.api.get_ad_image"
                f"?name={quote(ad.name, safe='')}"
            )

    return ads


@frappe.whitelist(allow_guest=True)
def get_ad_image(name):
    imageUrl = frappe.db.get_value("Ad Img", name, "ad_img")
    parsedUrl = urlparse(imageUrl or "")

    if parsedUrl.scheme != "https" or parsedUrl.hostname != adImageHost:
        frappe.throw(
            "Advertisement image URL is not allowed.",
            frappe.PermissionError
        )

    try:
        with requests.get(
            imageUrl,
            timeout=(5, 15),
            stream=True
        ) as upstream:
            upstream.raise_for_status()

            contentType = upstream.headers.get(
                "Content-Type", ""
            ).split(";", 1)[0].lower()

            if contentType not in allowedAdImageTypes:
                frappe.throw(
                    "Advertisement URL did not return an image.",
                    frappe.ValidationError
                )

            contentLength = int(
                upstream.headers.get("Content-Length", 0) or 0
            )

            if contentLength > maxAdImageBytes:
                frappe.throw(
                    "Advertisement image is too large.",
                    frappe.ValidationError
                )

            imageContent = bytearray()

            for chunk in upstream.iter_content(chunk_size=64 * 1024):
                imageContent.extend(chunk)

                if len(imageContent) > maxAdImageBytes:
                    frappe.throw(
                        "Advertisement image is too large.",
                        frappe.ValidationError
                    )

    except requests.RequestException:
        frappe.throw(
            "Could not load advertisement image.",
            frappe.ValidationError
        )

    extension = {
        "image/jpeg": "jpg",
        "image/png": "png",
        "image/webp": "webp",
        "image/gif": "gif",
        "image/avif": "avif",
    }[contentType]

    frappe.response.update({
        "type": "download",
        "filename": f"advertisement.{extension}",
        "content_type": contentType,
        "display_content_as": "inline",
        "filecontent": bytes(imageContent),
    })

    frappe.local.response_headers["Cache-Control"] = "public, max-age=86400"
