import mimetypes
import re

import frappe
from frappe.utils import cint
from frappe.utils.password import update_password as updatePassword

from .common import customerRole, _read_profile_image_upload, check_cart_user


@frappe.whitelist(allow_guest=True, methods=["GET"])
def get_csrf_token():
    """Return the current session's CSRF token for the standalone Vite frontend."""

    from frappe.sessions import get_csrf_token as getSessionCsrfToken

    return getSessionCsrfToken()


@frappe.whitelist(allow_guest=True, methods=["POST"])
def upload_profile_image():
    """Upload a validated public profile image before a guest creates an account."""

    if frappe.session.user != "Guest":
        frappe.throw("Profile images can only be uploaded during registration")

    content, extension = _read_profile_image_upload()

    fileDoc = frappe.get_doc({
        "doctype": "File",
        "file_name": f"profile-image.{extension}",
        "folder": "Home",
        "is_private": 0,
        "content": content,
    })

    fileDoc.insert(ignore_permissions=True)

    return {"file_url": fileDoc.file_url}


@frappe.whitelist(methods=["POST"])
def update_current_user_profile_image():
    """Upload a public profile image and assign it to the signed-in user."""

    user = frappe.session.user

    if not user or user == "Guest":
        frappe.throw("Please login first", frappe.PermissionError)

    content, extension = _read_profile_image_upload()

    fileDoc = frappe.get_doc({
        "doctype": "File",
        "file_name": f"profile-image-{frappe.generate_hash(length=8)}.{extension}",
        "folder": "Home",
        "is_private": 0,
        "content": content,
    })

    fileDoc.insert(ignore_permissions=True)

    frappe.db.set_value("User", user, "user_image", fileDoc.file_url)

    return {"user_image": fileDoc.file_url}


@frappe.whitelist(allow_guest=True, methods=["POST"])
def register_customer(
    firstName,
    email,
    password,
    confirmPassword,
    lastName="",
    profileImage=""
):
    firstName = (firstName or "").strip()
    lastName = (lastName or "").strip()
    email = (email or "").strip().lower()
    password = password or ""
    confirmPassword = confirmPassword or ""
    profileImage = (profileImage or "").strip()

    if not firstName:
        frappe.throw("Please enter your first name")

    if not email:
        frappe.throw("Please enter your email address")

    if not password:
        frappe.throw("Please enter your password")

    if not confirmPassword:
        frappe.throw("Please confirm your password")

    if not profileImage:
        frappe.throw("Please upload your profile photo")

    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        frappe.throw("Please enter a valid email address")

    if len(password) < 8:
        frappe.throw("Password must be at least 8 characters")

    if len(password) > 512:
        frappe.throw("Password is too long")

    if password != confirmPassword:
        frappe.throw("Passwords do not match")

    if frappe.db.exists("User", email):
        frappe.throw("This email is already registered")

    if not frappe.db.exists("Role", customerRole):
        frappe.throw(
            "BuyNew Customer role does not exist. Please create the role first."
        )

    # Validate uploaded profile image
    if not profileImage.startswith("/files/"):
        frappe.throw("Invalid profile image")

    uploadedFiles = frappe.get_all(
        "File",
        filters={
            "file_url": profileImage,
            "is_private": 0,
            "owner": frappe.session.user,
        },
        fields=[
            "name",
            "file_url",
            "file_name",
            "file_size",
            "owner"
        ],
        limit_page_length=1
    )

    if not uploadedFiles:
        frappe.throw("Profile image not found. Please upload again.")

    imageFile = uploadedFiles[0]

    if imageFile.owner != frappe.session.user:
        frappe.throw("Invalid profile image upload")

    contentType = mimetypes.guess_type(imageFile.file_name or "")[0]

    if (contentType or "").lower() not in {
        "image/jpeg",
        "image/png",
        "image/gif"
    }:
        frappe.throw("Only JPG, PNG and GIF images are allowed")

    if cint(imageFile.file_size) > 5 * 1024 * 1024:
        frappe.throw("Profile image must be less than 5 MB")

    # Create customer account
    user = frappe.get_doc({
        "doctype": "User",
        "email": email,
        "first_name": firstName,
        "last_name": lastName,
        "user_image": imageFile.file_url,
        "enabled": 1,
        "user_type": "Website User",
        "send_welcome_email": 0,
        "roles": [{"role": customerRole}]
    })

    user.flags.no_welcome_mail = True
    user.insert(ignore_permissions=True)

    updatePassword(user.name, password)

    frappe.local.login_manager.login_as(user.name)

    return {
        "success": True,
        "logged_in": True,
        "message": "Account created successfully",
        "user": {
            "email": user.name,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "user_image": user.user_image,
            "role": customerRole
        }
    }


@frappe.whitelist(allow_guest=True)
def get_session_user():
    return frappe.session.user or "Guest"


@frappe.whitelist()
def get_current_user_profile():
    user = check_cart_user()

    profile = frappe.db.get_value(
        "User",
        user,
        ["name", "full_name", "email", "mobile_no", "user_image"],
        as_dict=True
    )

    if not profile:
        frappe.throw(
            "User profile not found",
            frappe.DoesNotExistError
        )

    return profile
