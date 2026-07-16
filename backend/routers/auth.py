"""Auth routes and session cookie helpers."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel

from backend.config_bridge import BrandManager
from backend.services.auth_service import resolve_login
from backend.session_store import clear_analysis, new_session_id, update_session

router = APIRouter(prefix="/api/auth", tags=["auth"])

SESSION_COOKIE = "xiotz_session"


class BrandBody(BaseModel):
    brand: str


class LoginBody(BaseModel):
    brand: str
    username: str
    password: str
    customer_id: str | None = None


def get_auth(request: Request) -> dict:
    user = request.session.get("user")
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


@router.post("/brand")
def set_brand(body: BrandBody, request: Request):
    brand = body.brand.strip().lower()
    if brand not in ("xiotz", "unishield"):
        raise HTTPException(status_code=400, detail="brand must be xiotz or unishield")
    request.session["brand"] = brand
    colors = BrandManager(brand).get_colors()
    return {"brand": brand, "colors": colors}


@router.post("/login")
def login(body: LoginBody, request: Request, response: Response):
    result = resolve_login(body.brand, body.username, body.password, body.customer_id)
    if not result.get("ok"):
        raise HTTPException(status_code=401, detail=result.get("error", "Login failed"))

    sid = request.session.get("sid") or new_session_id()
    request.session["sid"] = sid
    request.session["user"] = {
        "brand": result["brand"],
        "es_username": result["es_username"],
        "es_password": result["es_password"],
        "display_username": result["display_username"],
        "customer_id": result["customer_id"],
        "customer_name": result["customer_name"],
        "customer_address": result["customer_address"],
        "active_base_url": result["active_base_url"],
    }
    update_session(
        sid,
        customer_id=result["customer_id"],
        customer_name=result["customer_name"],
        customer_address=result["customer_address"],
        active_base_url=result["active_base_url"],
    )
    colors = BrandManager(result["brand"]).get_colors()
    return {
        "ok": True,
        "user": {
            "brand": result["brand"],
            "username": result["display_username"],
            "customer_id": result["customer_id"],
            "customer_name": result["customer_name"],
            "customer_address": result["customer_address"],
            "active_base_url": result["active_base_url"],
        },
        "colors": colors,
    }


@router.post("/logout")
def logout(request: Request):
    sid = request.session.get("sid")
    if sid:
        clear_analysis(sid)
    request.session.clear()
    return {"ok": True}


@router.get("/me")
def me(request: Request):
    user = request.session.get("user")
    if not user:
        return {"authenticated": False}
    brand = user.get("brand", "xiotz")
    colors = BrandManager(brand).get_colors()
    return {
        "authenticated": True,
        "user": {
            "brand": brand,
            "username": user.get("display_username"),
            "customer_id": user.get("customer_id"),
            "customer_name": user.get("customer_name"),
            "customer_address": user.get("customer_address"),
            "active_base_url": user.get("active_base_url"),
        },
        "colors": colors,
    }
