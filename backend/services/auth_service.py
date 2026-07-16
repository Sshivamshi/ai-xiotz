"""Authentication helpers."""
from __future__ import annotations

import requests
import urllib3

from backend.config_bridge import CUSTOMERS
from backend.secrets_loader import get_brand_portal_credentials, get_es_credentials

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def authenticate_user(username: str, password: str, base_url: str) -> bool:
    try:
        response = requests.get(
            base_url,
            auth=(username, password),
            verify=False,
            timeout=20,
            allow_redirects=False,
        )
        return response.status_code != 401
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout, Exception):
        return False


def resolve_login(brand: str, username: str, password: str, customer_id: str | None = None) -> dict:
    cust_id = customer_id or next(iter(CUSTOMERS.keys()))
    customer = CUSTOMERS[cust_id]
    base_url = customer["url"]

    auth_username = username
    auth_password = password

    if brand.lower() == "unishield":
        portal = get_brand_portal_credentials("unishield")
        if username != portal["username"] or password != portal["password"]:
            return {"ok": False, "error": "Invalid UniShield username or password."}
        auth_username = portal["es_username"] or username
        auth_password = portal["es_password"] or password
    else:
        backend_user, backend_pass = get_es_credentials()
        # Prefer secrets-backed ES creds when present (matches Streamlit behavior).
        if backend_user and backend_pass:
            auth_username, auth_password = backend_user, backend_pass

    if not authenticate_user(auth_username, auth_password, base_url):
        return {
            "ok": False,
            "error": "Authentication failed. Check credentials or VPN connection.",
        }

    return {
        "ok": True,
        "brand": brand.lower(),
        "es_username": auth_username,
        "es_password": auth_password,
        "customer_id": cust_id,
        "customer_name": customer["name"],
        "customer_address": customer.get("address", ""),
        "active_base_url": base_url,
        "display_username": username,
    }
