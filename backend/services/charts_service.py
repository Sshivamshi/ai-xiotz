"""Chart aggregation helpers for Plotly.js."""
from __future__ import annotations

from collections import Counter
from typing import Any

from backend.services.helpers import get_nested_value


def build_chart_payloads(hits: list, fields: list[str], limit: int = 15) -> list[dict[str, Any]]:
    charts = []
    for field in fields:
        values = [get_nested_value(hit.get("_source", {}), field) for hit in hits]
        cleaned = [str(v) for v in values if v is not None and v != ""]
        if not cleaned:
            continue
        counted = Counter(cleaned).most_common(limit)
        labels = [item[0] for item in counted]
        counts = [item[1] for item in counted]
        charts.append(
            {
                "field": field,
                "title": field.replace(".", " ").title(),
                "labels": labels,
                "values": counts,
            }
        )
    return charts
