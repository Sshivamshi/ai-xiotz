"""Forensic chat service using Gemini (+ optional PandasQueryEngine)."""
from __future__ import annotations

import json
from typing import Any

import pandas as pd

from backend.secrets_loader import get_api_keys
from backend.services.ai_service import call_gemini_with_rotation


def _flatten_hits(hits: list) -> pd.DataFrame:
    rows = []
    for hit in hits:
        src = hit.get("_source", {}) if isinstance(hit, dict) else {}
        flat = {"_index": hit.get("_index"), "_query_name": hit.get("_query_name")}
        for key, value in _flatten_dict(src).items():
            flat[key] = value
        rows.append(flat)
    return pd.DataFrame(rows)


def _flatten_dict(data: dict, prefix: str = "") -> dict:
    out = {}
    for key, value in (data or {}).items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            out.update(_flatten_dict(value, path))
        elif isinstance(value, list):
            out[path] = json.dumps(value)
        else:
            out[path] = value
    return out


def suggested_questions_for_hits(hits: list) -> list[str]:
    if not hits:
        return []
    return [
        "Which hosts have the most alerts?",
        "What are the highest severity events?",
        "Summarize the top rule descriptions.",
        "Are there any brute-force or login failure patterns?",
        "List the most frequent source IPs if present.",
    ]


def answer_forensic_question(hits: list, question: str, history: list[dict] | None = None) -> dict[str, Any]:
    keys = get_api_keys()
    primary = keys.get("GEMINI_API_Forensic_Chat") or keys.get("GEMINI_API_AI_Summary")
    if not primary:
        return {
            "ok": False,
            "error": "Forensic Chat is disabled. Set GEMINI_API_Forensic_Chat in secrets.",
        }

    df = _flatten_hits(hits[:5000])
    sample = df.head(30).to_csv(index=False)
    schema = ", ".join(list(df.columns)[:60])
    history = history or []
    recent = "\n".join(
        f"{m.get('role', 'user')}: {m.get('content', '')}" for m in history[-6:]
    )
    prompt = f"""
You are a forensic security analyst answering questions about event data.

Schema columns: {schema}

Sample rows (CSV):
{sample}

Recent conversation:
{recent}

User question: {question}

Answer clearly with evidence from the data. Use short paragraphs and bullets.
If a column is missing, say so.
"""
    notices = []
    try:
        answer = call_gemini_with_rotation(prompt)
    except Exception as exc:
        return {"ok": False, "error": str(exc), "notices": notices}

    return {
        "ok": True,
        "answer": answer,
        "notices": notices,
        "suggested_questions": suggested_questions_for_hits(hits),
    }
