"""Catalog and filter endpoints."""
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from backend.config_bridge import AI_ENGINES, CUSTOMERS, QUERY_MAP
from backend.routers.auth import get_auth
from backend.services.es_service import fetch_unique_values

router = APIRouter(prefix="/api/catalog", tags=["catalog"])
filters_router = APIRouter(prefix="/api/filters", tags=["filters"])


@router.get("/customers")
def customers(_: dict = Depends(get_auth)):
    return {
        "customers": [
            {"id": cid, "name": info["name"], "address": info.get("address", ""), "url": info["url"]}
            for cid, info in CUSTOMERS.items()
        ]
    }


@router.get("/queries")
def queries(_: dict = Depends(get_auth)):
    tree = {}
    for main, features in QUERY_MAP.items():
        tree[main] = {}
        for feature, query_list in features.items():
            tree[main][feature] = [
                {
                    "name": q["name"],
                    "index": q["index"],
                    "fields": q.get("fields", []),
                    "key_field": q.get("key_field"),
                    "query": q["query"],
                }
                for q in query_list
            ]
    return {"query_map": tree, "ai_engines": AI_ENGINES}


@router.get("/engines")
def engines(_: dict = Depends(get_auth)):
    return {"ai_engines": AI_ENGINES}


class AgentsBody(BaseModel):
    main_category: str
    sub_category: str
    selected_query_names: list[str] = Field(default_factory=list)
    days: int = 7
    custom_start: str | None = None
    custom_end: str | None = None


@filters_router.post("/agents")
def load_agents(body: AgentsBody, request: Request, user: dict = Depends(get_auth)):
    feature_map = QUERY_MAP.get(body.main_category, {})
    queries = feature_map.get(body.sub_category, [])
    if body.selected_query_names:
        queries = [q for q in queries if q["name"] in body.selected_query_names]
    if not queries:
        raise HTTPException(status_code=400, detail="No queries selected")

    if body.custom_start and body.custom_end:
        es_start = body.custom_start
        es_end = body.custom_end
    else:
        end = datetime.utcnow()
        start = end - timedelta(days=max(body.days, 1))
        es_start = start.strftime("%Y-%m-%dT%H:%M:%S")
        es_end = end.strftime("%Y-%m-%dT%H:%M:%S")

    key_fields = sorted({q.get("key_field") for q in queries if q.get("key_field")})
    result = {}
    logs = []
    for key_field in key_fields:
        values, working_field, field_logs = fetch_unique_values(
            key_field=key_field,
            relevant_queries=queries,
            es_start_time=es_start,
            es_end_time=es_end,
            username=user["es_username"],
            password=user["es_password"],
            base_url=user["active_base_url"],
        )
        logs.extend(field_logs)
        result[key_field] = {"values": values, "working_field": working_field}
    return {"filters": result, "logs": logs, "es_start_time": es_start, "es_end_time": es_end}
