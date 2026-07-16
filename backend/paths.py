"""Shared filesystem paths for the FastAPI backend."""
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"
WEB_DIR = PROJECT_ROOT / "web"
TEMPLATES_DIR = WEB_DIR / "templates"
STATIC_DIR = WEB_DIR / "static"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
FRONTEND_DIST_DIR = FRONTEND_DIR / "dist"
CONFIG_DIR = PROJECT_ROOT / "config"
# Preferred location after Streamlit removal. Legacy path kept as temporary fallback.
SECRETS_PATH = CONFIG_DIR / "secrets.toml"
LEGACY_SECRETS_PATH = PROJECT_ROOT / ".streamlit" / "secrets.toml"
BRANDING_DIR = PROJECT_ROOT / "branding" / "brands"
OUTPUT_DIR = PROJECT_ROOT / "output"


def resolve_secrets_path() -> Path | None:
    """Return the first existing secrets file (config first, then legacy .streamlit)."""
    if SECRETS_PATH.exists():
        return SECRETS_PATH
    if LEGACY_SECRETS_PATH.exists():
        return LEGACY_SECRETS_PATH
    return None
