"""Shared helpers extracted from the Streamlit UI."""
from __future__ import annotations

from typing import Any


def get_nested_value(data_dict: Any, key_string: str) -> Any:
    if not key_string:
        return None
    keys = key_string.split(".")
    val = data_dict
    try:
        for key in keys:
            val = val[key]
        return val
    except (TypeError, KeyError, IndexError):
        return None


def dataframe_to_table(df) -> dict[str, Any]:
    """Serialize a pandas DataFrame to {columns, rows} JSON."""
    if df is None:
        return {"columns": [], "rows": []}
    columns = [str(c) for c in df.columns.tolist()]
    rows = []
    for _, row in df.iterrows():
        rows.append({col: _json_safe(row[col]) for col in columns})
    return {"columns": columns, "rows": rows}


def _json_safe(value: Any) -> Any:
    if value is None:
        return None
    try:
        import math
        if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
            return None
    except Exception:
        pass
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass
    return value if isinstance(value, (str, int, float, bool, list, dict)) else str(value)


def calculate_cyber_risk_index(hits: list) -> tuple[float, str]:
    if not hits:
        return 0.0, "N/A"
    levels = [get_nested_value(h.get("_source", {}), "rule.level") for h in hits]
    valid_levels = [level for level in levels if isinstance(level, (int, float))]
    if not valid_levels:
        return 0.0, "Low"
    max_level = max(valid_levels)
    avg_level = sum(valid_levels) / len(valid_levels)
    count = len(hits)
    norm_max = min(max_level / 12.0, 1.0) * 100
    norm_avg = min(avg_level / 8.0, 1.0) * 100
    norm_vol = min(count / 1000.0, 1.0) * 100
    risk_score = round(min((norm_max * 0.5) + (norm_avg * 0.3) + (norm_vol * 0.2), 100.0), 2)
    if risk_score > 80:
        rating = "Critical"
    elif risk_score > 60:
        rating = "High"
    elif risk_score > 40:
        rating = "Medium"
    else:
        rating = "Low"
    return risk_score, rating


def transform_hit_indexes(all_hits: list) -> None:
    replacements = (
        ("wazuh-alerts-", "xIoTz-Alerts-"),
        ("nidss-", "xIoTz-NIDS-"),
        ("winlogbeat-", "xIoTz-WinLogs-"),
        ("lfm-1.0-", "xIoTz-FileLogs-"),
        ("metricbeat-", "xIoTz-Metrics-"),
        ("heartbeat-", "xIoTz-Uptime-"),
        ("nfm-1.0-", "xIoTz-NFM-"),
    )
    for hit in all_hits:
        idx = hit.get("_index", "")
        if not idx:
            continue
        for old, new in replacements:
            if old in idx:
                hit["_index"] = idx.replace(old, new)
                break


def compute_kpis(hits: list) -> dict[str, Any]:
    levels = [get_nested_value(h.get("_source", {}), "rule.level") for h in hits]
    valid = [level for level in levels if isinstance(level, (int, float))]
    hosts = set()
    for hit in hits:
        src = hit.get("_source", {})
        for field in ("agent.name", "host.name", "winlog.computer_name", "node.hostname"):
            value = get_nested_value(src, field)
            if value:
                hosts.add(str(value))
                break
    descriptions = [
        get_nested_value(h.get("_source", {}), "rule.description") for h in hits
    ]
    top_alert = "N/A"
    if descriptions:
        from collections import Counter
        counted = Counter([d for d in descriptions if d])
        if counted:
            top_alert = counted.most_common(1)[0][0]
    return {
        "total_entries": len(hits),
        "unique_hosts": len(hosts),
        "avg_level": round(sum(valid) / len(valid), 2) if valid else 0,
        "max_level": max(valid) if valid else 0,
        "top_alert": top_alert,
    }
