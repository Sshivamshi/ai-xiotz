"""In-memory per-session analysis state (replaces Streamlit session_state)."""
from __future__ import annotations

import threading
import uuid
from typing import Any


_lock = threading.Lock()
_sessions: dict[str, dict[str, Any]] = {}
_jobs: dict[str, dict[str, Any]] = {}


def new_session_id() -> str:
    return uuid.uuid4().hex


def get_session(session_id: str | None) -> dict[str, Any]:
    if not session_id:
        return {}
    with _lock:
        return _sessions.setdefault(session_id, _empty_analysis_state())


def clear_analysis(session_id: str) -> None:
    with _lock:
        _sessions[session_id] = _empty_analysis_state()


def update_session(session_id: str, **kwargs: Any) -> dict[str, Any]:
    with _lock:
        state = _sessions.setdefault(session_id, _empty_analysis_state())
        state.update(kwargs)
        return state


def _empty_analysis_state() -> dict[str, Any]:
    return {
        "all_hits_data": [],
        "fields_to_visualize": [],
        "structured_report": None,
        "prediction_summary": "",
        "host_summary_json": "",
        "host_summary_filename": "host_summary.json",
        "json_data": "",
        "json_export_filepath": "",
        "json_export_filename": "",
        "report_duration_text": "Last 7 Days",
        "forensic_chat_messages": [],
        "suggested_questions": [],
        "forensic_data_version": 0,
        "ml_clusters": {},
        "ml_cluster_keywords": {},
        "ml_anomalies": [],
        "ml_anomaly_scores": [],
        "customer_name": "Valued Customer",
        "customer_address": "",
        "customer_id": "1",
        "active_base_url": "",
        "main_category": "",
        "sub_category": "",
        "logs": [],
    }


def create_job(payload: dict[str, Any]) -> str:
    job_id = uuid.uuid4().hex
    with _lock:
        _jobs[job_id] = {
            "id": job_id,
            "status": "queued",
            "progress": 0,
            "message": "Queued",
            "error": None,
            "result": None,
            "payload": payload,
        }
    return job_id


def get_job(job_id: str) -> dict[str, Any] | None:
    with _lock:
        job = _jobs.get(job_id)
        return dict(job) if job else None


def update_job(job_id: str, **kwargs: Any) -> None:
    with _lock:
        if job_id in _jobs:
            _jobs[job_id].update(kwargs)
