"""Generate job + report/risk/charts endpoints."""
from __future__ import annotations

import threading
from datetime import datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from backend.config_bridge import CUSTOMERS, QUERY_MAP
from backend.routers.auth import get_auth
from backend.services.charts_service import build_chart_payloads
from backend.services.generate_service import run_generate_pipeline
from backend.services.helpers import calculate_cyber_risk_index, compute_kpis
from backend.services.ml_service import top_entities
from backend.session_store import create_job, get_job, get_session, update_job, update_session

router = APIRouter(tags=["jobs"])


class GenerateBody(BaseModel):
    customer_id: str
    main_category: str
    sub_category: str
    selected_query_names: list[str]
    selected_fields: list[str] = Field(default_factory=list)
    fields_to_visualize: list[str] = Field(default_factory=list)
    days: int = 7
    custom_start: str | None = None
    custom_end: str | None = None
    report_duration_text: str = "Last 7 Days"
    custom_instructions: str = ""
    ai_choice: str | None = None
    selected_key_values_map: dict[str, list[str]] = Field(default_factory=dict)
    key_field_map: dict[str, str] = Field(default_factory=dict)
    customer_address: str | None = None
    run_ml: bool = True


def _resolve_time(body: GenerateBody) -> tuple[str, str, str]:
    if body.custom_start and body.custom_end:
        return body.custom_start, body.custom_end, body.report_duration_text or "Custom Range"
    end = datetime.utcnow()
    start = end - timedelta(days=max(body.days, 1))
    label = body.report_duration_text or f"Last {body.days} Day(s)"
    return start.strftime("%Y-%m-%dT%H:%M:%S"), end.strftime("%Y-%m-%dT%H:%M:%S"), label


@router.post("/api/jobs/generate")
def start_generate(body: GenerateBody, request: Request, user: dict = Depends(get_auth)):
    customer = CUSTOMERS.get(body.customer_id)
    if not customer:
        raise HTTPException(status_code=400, detail="Unknown customer")

    feature_map = QUERY_MAP.get(body.main_category, {})
    queries = [q for q in feature_map.get(body.sub_category, []) if q["name"] in body.selected_query_names]
    if not queries:
        raise HTTPException(status_code=400, detail="No matching queries")

    selected_fields = body.selected_fields
    if not selected_fields:
        field_set = []
        for q in queries:
            for f in q.get("fields", []):
                if f not in field_set:
                    field_set.append(f)
        selected_fields = field_set

    es_start, es_end, duration = _resolve_time(body)
    sid = request.session.get("sid")
    if not sid:
        raise HTTPException(status_code=401, detail="Missing session")

    # Update customer context on the session user + analysis store
    user["customer_id"] = body.customer_id
    user["customer_name"] = customer["name"]
    user["customer_address"] = body.customer_address if body.customer_address is not None else customer.get("address", "")
    user["active_base_url"] = customer["url"]
    request.session["user"] = user

    payload = {
        "selected_queries": queries,
        "selected_fields": selected_fields,
        "fields_to_visualize": body.fields_to_visualize or selected_fields[:5],
        "es_start_time": es_start,
        "es_end_time": es_end,
        "es_username": user["es_username"],
        "es_password": user["es_password"],
        "active_base_url": customer["url"],
        "customer_name": customer["name"],
        "main_category": body.main_category,
        "sub_category": body.sub_category,
        "custom_instructions": body.custom_instructions,
        "report_duration_text": duration,
        "ai_choice": body.ai_choice,
        "selected_key_values_map": body.selected_key_values_map,
        "key_field_map": body.key_field_map,
        "run_ml": body.run_ml,
        "session_id": sid,
    }
    job_id = create_job(payload)

    def worker():
        update_job(job_id, status="running", progress=1, message="Starting…")
        try:
            result = run_generate_pipeline(
                payload,
                progress=lambda p, m: update_job(job_id, progress=p, message=m),
                log=lambda m: None,
            )
            if not result.get("ok"):
                update_job(
                    job_id,
                    status="failed",
                    error=result.get("error"),
                    progress=100,
                    message="Failed",
                    result={"logs": result.get("logs") or []},
                )
                return
            # Persist analysis into session store (omit huge duplication if needed)
            update_session(
                sid,
                all_hits_data=result["all_hits_data"],
                fields_to_visualize=result["fields_to_visualize"],
                structured_report=result["structured_report"],
                prediction_summary=result["prediction_summary"],
                host_summary_json=result["host_summary_json"],
                host_summary_filename=result["host_summary_filename"],
                json_data=result["json_data"],
                json_export_filepath=result["json_export_filepath"],
                json_export_filename=result["json_export_filename"],
                report_duration_text=result["report_duration_text"],
                main_category=result["main_category"],
                sub_category=result["sub_category"],
                customer_name=result["customer_name"],
                ml_clusters=result.get("ml_clusters", {}),
                ml_cluster_keywords=result.get("ml_cluster_keywords", {}),
                ml_anomalies=result.get("ml_anomalies", []),
                ml_anomaly_scores=result.get("ml_anomaly_scores", []),
                forensic_chat_messages=[],
                suggested_questions=[],
                forensic_data_version=result.get("forensic_data_version", 1),
                logs=result.get("logs", []),
            )
            update_job(
                job_id,
                status="completed",
                progress=100,
                message="Complete",
                result={
                    "hit_count": len(result["all_hits_data"]),
                    "risk_index": result.get("risk_index"),
                    "risk_rating": result.get("risk_rating"),
                    "json_export_filename": result.get("json_export_filename"),
                },
            )
        except Exception as exc:
            update_job(job_id, status="failed", error=str(exc), progress=100, message="Failed")

    threading.Thread(target=worker, daemon=True).start()
    return {"job_id": job_id}


@router.get("/api/jobs/{job_id}")
def job_status(job_id: str, _: dict = Depends(get_auth)):
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return {
        "id": job["id"],
        "status": job["status"],
        "progress": job["progress"],
        "message": job["message"],
        "error": job["error"],
        "result": job["result"],
    }


@router.get("/api/report/current")
def report_current(request: Request, _: dict = Depends(get_auth)):
    state = get_session(request.session.get("sid"))
    report = state.get("structured_report")
    hits = state.get("all_hits_data") or []
    if not report:
        return {"ready": False}
    return {
        "ready": True,
        "report": report,
        "kpis": compute_kpis(hits),
        "duration": state.get("report_duration_text"),
        "customer_name": state.get("customer_name"),
    }


@router.get("/api/risk/current")
def risk_current(request: Request, _: dict = Depends(get_auth)):
    state = get_session(request.session.get("sid"))
    hits = state.get("all_hits_data") or []
    if not hits and not state.get("prediction_summary"):
        return {"ready": False}
    risk_val, risk_rating = calculate_cyber_risk_index(hits)
    synopsis = {}
    if state.get("host_summary_json"):
        import json

        try:
            synopsis = json.loads(state["host_summary_json"])
        except Exception:
            synopsis = {}
    return {
        "ready": True,
        "kpis": compute_kpis(hits),
        "risk_index": risk_val,
        "risk_rating": risk_rating,
        "prediction_summary": state.get("prediction_summary", ""),
        "host_synopsis": synopsis,
    }


@router.get("/api/charts/data")
def charts_data(request: Request, _: dict = Depends(get_auth)):
    state = get_session(request.session.get("sid"))
    hits = state.get("all_hits_data") or []
    fields = state.get("fields_to_visualize") or []
    if not hits:
        return {"ready": False, "charts": []}
    return {
        "ready": True,
        "kpis": compute_kpis(hits),
        "charts": build_chart_payloads(hits, fields),
    }


@router.get("/api/ml/current")
def ml_current(request: Request, _: dict = Depends(get_auth)):
    state = get_session(request.session.get("sid"))
    hits = state.get("all_hits_data") or []
    if not hits and not state.get("ml_clusters"):
        return {"ready": False}
    return {
        "ready": True,
        "top_entities": top_entities(hits) if hits else {},
        "clusters": state.get("ml_clusters") or {},
        "cluster_keywords": state.get("ml_cluster_keywords") or {},
        "anomalies": state.get("ml_anomalies") or [],
        "anomaly_scores": state.get("ml_anomaly_scores") or [],
        "hit_count": len(hits),
    }
