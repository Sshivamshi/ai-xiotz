"""FastAPI application entrypoint for the React SPA UI."""
from __future__ import annotations

import os
import secrets

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from backend.paths import BRANDING_DIR, FRONTEND_DIST_DIR, STATIC_DIR, TEMPLATES_DIR
from backend.routers import auth, catalog, entities, forensic, jobs, pdf

SESSION_SECRET = os.environ.get("XIOTZ_SESSION_SECRET") or secrets.token_hex(32)

app = FastAPI(title="xIoTz AI Security Analyst", version="2.0.0")
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    session_cookie="xiotz_session",
    same_site="lax",
    https_only=False,
)

app.include_router(auth.router)
app.include_router(catalog.router)
app.include_router(catalog.filters_router)
app.include_router(jobs.router)
app.include_router(forensic.router)
app.include_router(entities.router)
app.include_router(pdf.router)

# Legacy vanilla assets kept for reference
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
if BRANDING_DIR.exists():
    app.mount("/branding", StaticFiles(directory=str(BRANDING_DIR)), name="branding")

SPA_INDEX = FRONTEND_DIST_DIR / "index.html"
SPA_ASSETS = FRONTEND_DIST_DIR / "assets"
if SPA_ASSETS.exists():
    app.mount("/assets", StaticFiles(directory=str(SPA_ASSETS)), name="spa-assets")


@app.get("/api/health")
def health():
    return {"status": "ok"}


def _spa_or_legacy() -> FileResponse:
    if SPA_INDEX.exists():
        return FileResponse(SPA_INDEX)
    legacy = TEMPLATES_DIR / "index.html"
    if legacy.exists():
        return FileResponse(legacy)
    raise HTTPException(status_code=404, detail="Frontend not built. Run: cd frontend && npm run build")


@app.get("/", response_class=HTMLResponse)
def index():
    return _spa_or_legacy()


@app.get("/app", response_class=HTMLResponse)
def app_page():
    return _spa_or_legacy()


@app.get("/{full_path:path}", response_class=HTMLResponse)
def spa_fallback(full_path: str):
    """Serve SPA index for client-side routes (login, report, charts, …)."""
    if full_path.startswith(("api/", "static/", "branding/", "assets/")):
        raise HTTPException(status_code=404, detail="Not found")

    candidate = FRONTEND_DIST_DIR / full_path
    if candidate.is_file():
        return FileResponse(candidate)

    return _spa_or_legacy()
