"""PDF generation jobs."""
from __future__ import annotations

import threading

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel

from backend.routers.auth import get_auth
from backend.services.pdf_service import generate_pdf_from_markdown
from backend.session_store import create_job, get_job, get_session, update_job

router = APIRouter(prefix="/api/pdf", tags=["pdf"])


class PdfBody(BaseModel):
    kind: str = "report"  # report | charts


@router.post("/generate")
def generate_pdf(body: PdfBody, request: Request, user: dict = Depends(get_auth)):
    sid = request.session.get("sid")
    state = get_session(sid)
    report = state.get("structured_report")
    if not report and body.kind == "report":
        raise HTTPException(status_code=400, detail="Generate a report first.")

    if body.kind == "report":
        parts = [report.get("executive_summary", "")]
        for section in report.get("sections", []):
            parts.append(f"## {section.get('title', '')}\n\n{section.get('analysis', '')}")
        markdown_content = "\n\n".join(parts)
        title = "Cyber Intelligence Report"
        report_type = "IntelligenceReport"
    else:
        prediction = state.get("prediction_summary") or "No chart summary available."
        markdown_content = f"# Charts / Risk Summary\n\n{prediction}"
        title = "Statistical Infographics Summary"
        report_type = "ChartsSummary"

    payload = {
        "markdown": markdown_content,
        "customer_name": state.get("customer_name") or user.get("customer_name") or "Customer",
        "brand": user.get("brand", "xiotz"),
        "title": title,
        "report_type": report_type,
    }
    job_id = create_job(payload)

    def worker():
        update_job(job_id, status="running", progress=10, message="Rendering PDF…")
        try:
            result = generate_pdf_from_markdown(
                markdown_content=payload["markdown"],
                customer_name=payload["customer_name"],
                brand=payload["brand"],
                title=payload["title"],
                report_type=payload["report_type"],
            )
            update_job(
                job_id,
                status="completed",
                progress=100,
                message="PDF ready",
                result=result,
            )
        except Exception as exc:
            update_job(job_id, status="failed", error=str(exc), progress=100, message="Failed")

    threading.Thread(target=worker, daemon=True).start()
    return {"job_id": job_id}


@router.get("/download/{job_id}")
def download_pdf(job_id: str, _: dict = Depends(get_auth)):
    job = get_job(job_id)
    if not job or job.get("status") != "completed":
        raise HTTPException(status_code=404, detail="PDF not ready")
    path = (job.get("result") or {}).get("path")
    filename = (job.get("result") or {}).get("filename") or "report.pdf"
    if not path:
        raise HTTPException(status_code=404, detail="Missing PDF path")
    return FileResponse(path, filename=filename, media_type="application/pdf")
