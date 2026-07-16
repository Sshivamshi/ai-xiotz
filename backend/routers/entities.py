"""Entity Lens API (ported from entity_viewer)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from backend.config_bridge import EntityResolutionService
from backend.routers.auth import get_auth
from backend.secrets_loader import get_es_credentials

router = APIRouter(prefix="/api/entities", tags=["entities"])

_services: dict[str, EntityResolutionService] = {}


def _service_for(user: dict) -> EntityResolutionService:
    base_url = user.get("active_base_url") or ""
    username = user.get("es_username") or ""
    password = user.get("es_password") or ""
    if not username or not password:
        username, password = get_es_credentials()
    key = f"{base_url}|{username}"
    if key not in _services:
        _services[key] = EntityResolutionService(base_url=base_url, username=username, password=password)
    return _services[key]


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("")
def entities(refresh: bool = Query(False), user: dict = Depends(get_auth)):
    service = _service_for(user)
    return service.build_catalog(force=refresh)


@router.get("/{entity_id}")
def entity_detail(entity_id: str, user: dict = Depends(get_auth)):
    service = _service_for(user)
    service.build_catalog()
    try:
        return service.summarize_entity(entity_id)
    except KeyError as error:
        raise HTTPException(
            status_code=404,
            detail="Entity not found. Refresh the entity map and try again.",
        ) from error
