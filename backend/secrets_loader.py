"""Load API keys and credentials from config/secrets.toml (legacy .streamlit fallback)."""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

from backend.paths import resolve_secrets_path


def _parse_toml_lite(text: str) -> dict[str, Any]:
    """Minimal TOML parser for the project's secrets.toml shape (tables + simple values)."""
    root: dict[str, Any] = {}
    current: dict[str, Any] = root
    section_re = re.compile(r"^\[([^\]]+)\]\s*$")
    kv_re = re.compile(r"^([A-Za-z0-9_]+)\s*=\s*(.+)$")

    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        section_match = section_re.match(line)
        if section_match:
            parts = [p.strip() for p in section_match.group(1).split(".")]
            current = root
            for part in parts:
                current = current.setdefault(part, {})
            continue
        kv_match = kv_re.match(line)
        if not kv_match:
            continue
        key, raw_value = kv_match.group(1), kv_match.group(2).strip()
        current[key] = _parse_value(raw_value)
    return root


def _parse_value(raw: str) -> Any:
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        items = []
        for part in re.split(r",(?=(?:[^\"']*[\"'][^\"']*[\"'])*[^\"']*$)", inner):
            part = part.strip()
            if part:
                items.append(_parse_value(part))
        return items
    if (raw.startswith('"') and raw.endswith('"')) or (raw.startswith("'") and raw.endswith("'")):
        return raw[1:-1]
    if raw.lower() in ("true", "false"):
        return raw.lower() == "true"
    try:
        return int(raw)
    except ValueError:
        pass
    try:
        return float(raw)
    except ValueError:
        pass
    return raw


@lru_cache(maxsize=1)
def load_secrets() -> dict[str, Any]:
    secrets_path = resolve_secrets_path()
    if secrets_path is None:
        return {}
    return _parse_toml_lite(secrets_path.read_text(encoding="utf-8"))


def get_api_keys() -> dict[str, Any]:
    secrets = load_secrets()
    return secrets.get("api_keys", {}) or {}


def get_es_credentials() -> tuple[str, str]:
    secrets = load_secrets()
    creds = secrets.get("credentials", {}) or {}
    return str(creds.get("USERNAME", "") or ""), str(creds.get("PASSWORD", "") or "")


def get_brand_portal_credentials(brand: str) -> dict[str, str]:
    secrets = load_secrets()
    brand_creds = secrets.get("brand_credentials", {}) or {}
    unishield = secrets.get("unishield_credentials", {}) or {}
    xiotz = secrets.get("xiotz_credentials", {}) or {}

    if brand.lower() == "unishield":
        return {
            "username": str(
                brand_creds.get("unishield_username")
                or unishield.get("username")
                or "unishield"
            ),
            "password": str(
                brand_creds.get("unishield_password")
                or unishield.get("password")
                or "L@b4man1!"
            ),
            "es_username": str(
                brand_creds.get("unishield_es_username")
                or unishield.get("es_username")
                or get_es_credentials()[0]
            ),
            "es_password": str(
                brand_creds.get("unishield_es_password")
                or unishield.get("es_password")
                or get_es_credentials()[1]
            ),
        }
    return {
        "username": str(xiotz.get("username") or ""),
        "password": str(xiotz.get("password") or ""),
        "es_username": str(get_es_credentials()[0]),
        "es_password": str(get_es_credentials()[1]),
    }
