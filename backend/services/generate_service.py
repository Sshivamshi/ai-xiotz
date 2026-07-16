"""Report generation pipeline (ES fetch + AI summary + prediction + synopsis)."""
from __future__ import annotations

import json
import re
from textwrap import shorten
from typing import Any, Callable

import pandas as pd

from backend.services.ai_service import normalize_ai_choice, run_ai, run_prediction_ai
from backend.services.es_service import fetch_hits_for_queries
from backend.services.helpers import (
    calculate_cyber_risk_index,
    dataframe_to_table,
    get_nested_value,
)
from utils.output_manager import OutputManager


ProgressCb = Callable[[int, str], None]
LogCb = Callable[[str], None]


def _role_context(main_category: str, sub_category: str) -> tuple[str, str]:
    if "SOC" in main_category:
        return (
            "You are a Level 3 Security Analyst specializing in Threat Detection and Incident Response.",
            "Focus on identifying active attacks (Malware, Brute Force), critical severity alerts, and potential breaches.",
        )
    if "NOC" in main_category:
        if "AIM" in sub_category:
            return (
                "You are an IT Asset Manager.",
                "Focus on Inventory accuracy, unauthorized software/hardware, and unmanaged assets.",
            )
        return (
            "You are a Network Reliability Engineer (NRE) and System Administrator.",
            "Focus on system stability, uptime, resource exhaustion, and hardware failures.",
        )
    if "CSPM" in main_category:
        return (
            "You are a Cloud Security Architect specializing in O365/Azure.",
            "Focus on Identity risks, Impossible Travel, Data Exfiltration, and Mailbox threats.",
        )
    return ("You are an AI Security Analyst.", "Focus on general anomalies, security risks, and operational health.")


def _build_section_tables(q_name: str, q_hits: list, selected_fields: list[str]) -> list[dict]:
    is_vulnerability = "vulnerab" in q_name.lower() or "cve" in q_name.lower()
    is_resolved = "resolved" in q_name.lower()
    tables: list[dict] = []

    if is_vulnerability and q_hits:
        if not is_resolved:
            vuln_data = []
            for h in q_hits:
                src = h.get("_source", {})
                vuln_data.append(
                    {
                        "Vulnerability ID": get_nested_value(src, "vulnerability.id"),
                        "Package Name": get_nested_value(src, "vulnerability.package.name")
                        or get_nested_value(src, "data.vulnerability.package.name"),
                    }
                )
            v_df = pd.DataFrame(vuln_data)
            if "Vulnerability ID" in v_df.columns:
                t1 = (
                    v_df.groupby("Vulnerability ID")
                    .size()
                    .reset_index(name="Count")
                    .sort_values("Count", ascending=False)
                    .head(20)
                )
                tables.append({"title": "Active Vulnerabilities by ID", "table": dataframe_to_table(t1)})
            if "Package Name" in v_df.columns:
                t2 = (
                    v_df.groupby("Package Name")
                    .size()
                    .reset_index(name="Count")
                    .sort_values("Count", ascending=False)
                    .head(20)
                )
                tables.append({"title": "Vulnerabilities by Package", "table": dataframe_to_table(t2)})
        else:
            vuln_data = []
            for h in q_hits:
                src = h.get("_source", {})
                pkg = get_nested_value(src, "data.vulnerability.package.name") or get_nested_value(
                    src, "vulnerability.package.name"
                )
                vuln_data.append({"Package Name": pkg})
            v_df = pd.DataFrame(vuln_data)
            if "Package Name" in v_df.columns:
                t1 = (
                    v_df.groupby("Package Name")
                    .size()
                    .reset_index(name="Count")
                    .sort_values("Count", ascending=False)
                    .head(20)
                )
                tables.append({"title": "Resolved Vulnerabilities", "table": dataframe_to_table(t1)})

    if not tables:
        flattened_rows = []
        for h in q_hits:
            row = {}
            for field in selected_fields:
                val = get_nested_value(h.get("_source", {}), field)
                if isinstance(val, list):
                    val = str(val)
                row[field] = val
            flattened_rows.append(row)
        df_std = pd.DataFrame(flattened_rows).dropna(axis=1, how="all")
        cols_to_group = [c for c in selected_fields if c in df_std.columns and c != "@timestamp"][:5]
        if cols_to_group:
            df_agg = (
                df_std.groupby(cols_to_group)
                .size()
                .reset_index(name="Count")
                .sort_values("Count", ascending=False)
                .head(20)
            )
            rename_map = {c: c.replace(".", " ").title() for c in cols_to_group}
            df_agg = df_agg.rename(columns=rename_map)
            tables.append({"title": "Top Events Aggregation", "table": dataframe_to_table(df_agg)})
    return tables


def run_generate_pipeline(payload: dict[str, Any], progress: ProgressCb | None = None, log: LogCb | None = None) -> dict[str, Any]:
    def _progress(pct: int, msg: str) -> None:
        if progress:
            progress(pct, msg)

    def _log(msg: str) -> None:
        if log:
            log(msg)

    selected_queries = payload["selected_queries"]
    selected_fields = payload["selected_fields"]
    fields_to_visualize = payload.get("fields_to_visualize") or selected_fields[:5]
    es_start_time = payload["es_start_time"]
    es_end_time = payload["es_end_time"]
    username = payload["es_username"]
    password = payload["es_password"]
    active_base_url = payload["active_base_url"]
    customer_name = payload.get("customer_name", "UnknownCustomer")
    main_category = payload.get("main_category", "")
    sub_category = payload.get("sub_category", "")
    user_custom_instructions = payload.get("custom_instructions", "")
    report_duration_text = payload.get("report_duration_text", "Last 7 Days")
    ai_choice = normalize_ai_choice(payload.get("ai_choice"))
    run_ml = bool(payload.get("run_ml", True))

    _progress(5, "Fetching Elasticsearch data…")
    all_hits, fetch_logs = fetch_hits_for_queries(
        selected_queries=selected_queries,
        selected_fields=selected_fields,
        es_start_time=es_start_time,
        es_end_time=es_end_time,
        username=username,
        password=password,
        active_base_url=active_base_url,
        selected_key_values_map=payload.get("selected_key_values_map") or {},
        key_field_map=payload.get("key_field_map") or {},
        log_callback=_log,
    )
    logs: list[str] = list(fetch_logs)

    if not all_hits:
        error_detail = "No results found for the selected queries and time range."
        if any(line.lower().startswith("error") for line in logs):
            error_detail = "Elasticsearch fetch failed. " + " | ".join(logs[-5:])
        return {
            "ok": False,
            "error": error_detail,
            "logs": logs,
        }

    _progress(25, f"Retrieved {len(all_hits)} hits. Saving evidence…")
    json_string = json.dumps(all_hits, indent=2, ensure_ascii=False)
    output_manager = OutputManager()
    json_saved_path = output_manager.save_file(
        file_bytes=json_string.encode("utf-8"),
        customer_name=customer_name,
        report_type=f"{sub_category or 'Evidence'} Evidence",
        extension="json",
    )

    non_gemini = ai_choice != "Gemini (API key)"
    truncate_width = 80000 if non_gemini else 15000
    truncated = shorten(json.dumps(all_hits, ensure_ascii=False), width=truncate_width, placeholder="...")
    custom_instructions_text = ""
    if user_custom_instructions:
        custom_instructions_text = f"\n**ADDITIONAL USER INSTRUCTIONS (IMPORTANT):**\n{user_custom_instructions}\n"

    role_context, focus_area = _role_context(main_category, sub_category)
    if "1 Day" in report_duration_text:
        threat_landscape_period = "24-Hour"
    else:
        threat_landscape_period = report_duration_text

    all_query_names = [q["name"] for q in selected_queries]
    _progress(35, "Generating executive summary…")
    exec_prompt = f"""
{role_context}
Analyze the following high-level statistics for the **{report_duration_text}**.

Overview Context:
- Operation: {main_category} ({sub_category})
- Total Events: {len(all_hits)}
- Queries Executed: {', '.join(all_query_names)}
- User Fields: {', '.join(selected_fields)}

Your report MUST start with exactly this title: "# Executive Summary – {threat_landscape_period} Threat Landscape"

Provide a professional Executive Summary in Markdown (approx 300 words).

YOUR MISSION:
{focus_area}

{custom_instructions_text}

Data Sample (First 10 records):
{shorten(json.dumps(all_hits[:10], ensure_ascii=False), width=5000)}
"""
    exec_summary = re.sub(r"```[a-zA-Z]*", "", run_ai(exec_prompt, ai_choice)).strip()
    report_data = {
        "main_category": main_category,
        "sub_category": sub_category,
        "executive_summary": exec_summary,
        "sections": [],
    }

    hits_by_query: dict[str, list] = {}
    for hit in all_hits:
        q_name = hit.get("_query_name", "Unknown")
        hits_by_query.setdefault(q_name, []).append(hit)

    section_count = max(len(hits_by_query), 1)
    for idx, (q_name, q_hits) in enumerate(hits_by_query.items(), start=1):
        pct = 40 + int(40 * idx / section_count)
        _progress(pct, f"Analyzing category {idx}/{section_count}: {q_name}")
        tables = _build_section_tables(q_name, q_hits, selected_fields)
        tables_context = ""
        for table in tables:
            cols = table["table"]["columns"]
            rows = table["table"]["rows"]
            header = " | ".join(cols)
            body = "\n".join(" | ".join(str(r.get(c, "")) for c in cols) for r in rows[:20])
            tables_context += f"\n### {table['title']}\n{header}\n{body}\n"

        cat_prompt = f"""
{role_context}
Analyze the following **Aggregated Data** for the category: **{q_name}**.

Data Context (Top Aggregated Events):
{tables_context}

Provide a concise but insightful analysis with remediation guidance.
{custom_instructions_text}
"""
        cat_analysis = re.sub(r"```[a-zA-Z]*", "", run_ai(cat_prompt, ai_choice)).strip()
        report_data["sections"].append(
            {"title": q_name, "tables": tables, "analysis": cat_analysis}
        )

    host_summary_json = ""
    host_summary_filename = "host_summary.json"
    _progress(82, "Generating per-host synopsis…")
    try:
        json_prompt = f"""
Analyze the following JSON data and create a detailed per-host summary.
DATA:
{truncated}

Return ONLY a valid JSON object with hostnames as keys. Each value must include:
"key_findings", "alerts_summary", "recommendation", "risk_score" (Low/Medium/High).
"""
        json_summary_raw = run_ai(json_prompt, ai_choice)
        cleaned = json_summary_raw.strip().strip("```json").strip("```")
        parsed = json.loads(cleaned)
        host_summary_json = json.dumps(parsed, indent=2)
        host_path = output_manager.save_file(
            file_bytes=host_summary_json.encode("utf-8"),
            customer_name=customer_name,
            report_type=f"{main_category} Synopsis Data",
            extension="json",
        )
        host_summary_filename = host_path.split("/")[-1]
    except Exception as exc:
        logs.append(f"Host synopsis failed: {exc}")

    _progress(90, "Generating risk predictions…")
    risk_val, risk_rating = calculate_cyber_risk_index(all_hits)
    prediction_prompt = f"""
You are an advanced Cybersecurity Threat Forecaster.
Data Context:
Calculated Cyber Risk Index: {risk_val}/100 ({risk_rating})
{truncated}

Produce prediction-oriented risk insights with evidence, projected outcome, and expected timeline.
Include a summary table.
"""
    prediction_summary = run_prediction_ai(prediction_prompt)

    ml_result = {}
    if run_ml:
        _progress(95, "Running ML analytics…")
        try:
            from backend.services.ml_service import analyze_hits

            ml_result = analyze_hits(all_hits)
        except Exception as exc:
            logs.append(f"ML analysis failed: {exc}")

    _progress(100, "Complete")
    return {
        "ok": True,
        "logs": logs,
        "all_hits_data": all_hits,
        "fields_to_visualize": fields_to_visualize,
        "structured_report": report_data,
        "prediction_summary": prediction_summary,
        "host_summary_json": host_summary_json,
        "host_summary_filename": host_summary_filename,
        "json_data": json_string,
        "json_export_filepath": json_saved_path,
        "json_export_filename": json_saved_path.split("/")[-1],
        "report_duration_text": report_duration_text,
        "main_category": main_category,
        "sub_category": sub_category,
        "customer_name": customer_name,
        "risk_index": risk_val,
        "risk_rating": risk_rating,
        "ml_clusters": ml_result.get("ml_clusters", {}),
        "ml_cluster_keywords": ml_result.get("ml_cluster_keywords", {}),
        "ml_anomalies": ml_result.get("ml_anomalies", []),
        "ml_anomaly_scores": ml_result.get("ml_anomaly_scores", []),
        "forensic_chat_messages": [],
        "suggested_questions": [],
        "forensic_data_version": 1,
    }
