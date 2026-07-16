"""Forensic chat and download endpoints."""
from __future__ import annotations

import json
import os

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel

from backend.routers.auth import get_auth
from backend.services.forensic_service import answer_forensic_question, suggested_questions_for_hits
from backend.session_store import get_session, update_session

router = APIRouter(prefix="/api/forensic", tags=["forensic"])


class ChatBody(BaseModel):
    message: str


@router.get("/status")
def status(request: Request, _: dict = Depends(get_auth)):
    state = get_session(request.session.get("sid"))
    ready = bool(state.get("json_data") or state.get("all_hits_data"))
    return {
        "ready": ready,
        "messages": state.get("forensic_chat_messages") or [],
        "suggested_questions": state.get("suggested_questions")
        or (suggested_questions_for_hits(state.get("all_hits_data") or []) if ready else []),
        "evidence_filename": state.get("json_export_filename"),
        "synopsis_filename": state.get("host_summary_filename"),
    }


@router.post("/chat")
def chat(body: ChatBody, request: Request, _: dict = Depends(get_auth)):
    sid = request.session.get("sid")
    state = get_session(sid)
    hits = state.get("all_hits_data") or []
    if not hits:
        raise HTTPException(status_code=400, detail="Generate a report first to activate Forensic Chat.")

    messages = list(state.get("forensic_chat_messages") or [])
    messages.append({"role": "user", "content": body.message})
    result = answer_forensic_question(hits, body.message, messages)
    if not result.get("ok"):
        raise HTTPException(status_code=500, detail=result.get("error", "Chat failed"))
    messages.append({"role": "assistant", "content": result["answer"]})
    update_session(
        sid,
        forensic_chat_messages=messages,
        suggested_questions=result.get("suggested_questions") or [],
    )
    return {
        "answer": result["answer"],
        "messages": messages,
        "suggested_questions": result.get("suggested_questions") or [],
        "notices": result.get("notices") or [],
    }


@router.post("/clear")
def clear_chat(request: Request, _: dict = Depends(get_auth)):
    sid = request.session.get("sid")
    update_session(sid, forensic_chat_messages=[], suggested_questions=[])
    return {"ok": True}


@router.get("/download/evidence")
def download_evidence(request: Request, _: dict = Depends(get_auth)):
    state = get_session(request.session.get("sid"))
    path = state.get("json_export_filepath")
    if path and os.path.exists(path):
        return FileResponse(path, filename=os.path.basename(path), media_type="application/json")
    data = state.get("json_data")
    if not data:
        raise HTTPException(status_code=404, detail="No evidence JSON available")
    return Response(
        content=data,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="evidence.json"'},
    )


@router.get("/download/synopsis")
def download_synopsis(request: Request, _: dict = Depends(get_auth)):
    state = get_session(request.session.get("sid"))
    data = state.get("host_summary_json")
    if not data:
        raise HTTPException(status_code=404, detail="No synopsis JSON available")
    filename = state.get("host_summary_filename") or "host_summary.json"
    return Response(
        content=data,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
