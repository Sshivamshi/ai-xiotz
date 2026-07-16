"""Elasticsearch fetch and filter helpers."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import requests
import urllib3

from backend.services.helpers import transform_hit_indexes

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def build_search_url(active_base_url: str, index_pattern: str) -> str:
    """Build a stable ES _search URL without double-slash bugs from URL_MAP/BASE_URL."""
    base = (active_base_url or "").rstrip("/")
    index = (index_pattern or "").lstrip("/")
    if not base or not index:
        raise ValueError(f"Invalid search URL parts: base={active_base_url!r} index={index_pattern!r}")
    return f"{base}/{index}/_search"


def fetch_unique_values(
    key_field: str,
    relevant_queries: list[dict],
    es_start_time: str,
    es_end_time: str,
    username: str,
    password: str,
    base_url: str,
) -> tuple[list, str | None, list[str]]:
    logs: list[str] = []
    logs.append(f"Fetching unique values for '{key_field}'...")
    relevant_indices = sorted(
        list({q["index"] for q in relevant_queries if q.get("key_field") == key_field})
    )
    query_strings = [
        f"({q['query']})" for q in relevant_queries if q.get("key_field") == key_field
    ]
    if not relevant_indices or not query_strings:
        logs.append(f"No relevant queries found for {key_field}.")
        return [], None, logs

    combined_query_string = " OR ".join(query_strings)
    indices_str = ",".join(relevant_indices)
    target_url = build_search_url(base_url, indices_str)
    payload: dict[str, Any] = {
        "size": 0,
        "query": {
            "bool": {
                "must": [
                    {"query_string": {"query": combined_query_string}},
                    {"range": {"@timestamp": {"gte": es_start_time, "lte": es_end_time}}},
                ]
            }
        },
        "aggs": {"unique_values": {"terms": {"size": 1000}}},
    }

    for aggregation_field in (f"{key_field}.keyword", key_field):
        payload["aggs"]["unique_values"]["terms"]["field"] = aggregation_field
        try:
            response = requests.post(
                target_url,
                auth=(username, password),
                headers={"Content-Type": "application/json"},
                json=payload,
                verify=False,
                timeout=20,
            )
            response.raise_for_status()
            buckets = (
                response.json()
                .get("aggregations", {})
                .get("unique_values", {})
                .get("buckets", [])
            )
            if buckets:
                values = [b["key"] for b in buckets if b.get("key") is not None]
                logs.append(f"Found {len(values)} unique values using field '{aggregation_field}'.")
                return sorted(values), aggregation_field, logs
            logs.append(f"No values found with '{aggregation_field}'.")
        except Exception as exc:
            logs.append(f"Aggregation on '{aggregation_field}' failed: {exc}")
    return [], None, logs


def fetch_hits_for_queries(
    selected_queries: list[dict],
    selected_fields: list[str],
    es_start_time: str,
    es_end_time: str,
    username: str,
    password: str,
    active_base_url: str,
    selected_key_values_map: dict | None = None,
    key_field_map: dict | None = None,
    log_callback=None,
) -> tuple[list[dict], list[str]]:
    """Fetch hits for each query. Returns (hits, logs)."""
    selected_key_values_map = selected_key_values_map or {}
    key_field_map = key_field_map or {}
    all_hits: list[dict] = []
    logs: list[str] = []

    def log(msg: str) -> None:
        logs.append(msg)
        if log_callback:
            log_callback(msg)

    for query_obj in selected_queries:
        query_name = query_obj["name"]
        index_pattern = query_obj["index"]
        query_string = query_obj["query"]
        query_key_field = query_obj.get("key_field")

        try:
            target_url = build_search_url(active_base_url, index_pattern)
        except ValueError as exc:
            log(f"Skipping '{query_name}': {exc}")
            continue

        if "wazuh-states-inventory" in index_pattern:
            must_clauses = [{"query_string": {"query": query_string}}]
            sort_param: list = []
        elif "wazuh-states-vulnerabilities" in index_pattern:
            time_field = "vulnerability.detected_at"
            start_date_str = (datetime.now() - timedelta(days=730)).strftime("%Y-%m-%dT%H:%M:%S")
            end_date_str = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
            must_clauses = [
                {"query_string": {"query": query_string}},
                {"range": {time_field: {"gte": start_date_str, "lte": end_date_str}}},
            ]
            sort_param = [{time_field: {"order": "desc"}}]
        else:
            time_field = "@timestamp"
            must_clauses = [
                {"query_string": {"query": query_string}},
                {"range": {time_field: {"gte": es_start_time, "lte": es_end_time}}},
            ]
            sort_param = [{time_field: {"order": "desc"}}]

        if query_key_field and query_key_field in selected_key_values_map:
            filter_values = selected_key_values_map[query_key_field]
            filter_field = key_field_map.get(query_key_field)
            if filter_values and filter_field:
                must_clauses.append({"terms": {filter_field: filter_values}})

        payload: dict[str, Any] = {
            "size": 10000,
            "_source": selected_fields,
            "query": {"bool": {"must": must_clauses}},
        }
        if sort_param:
            payload["sort"] = sort_param

        try:
            response = requests.post(
                target_url,
                auth=(username, password),
                headers={"Content-Type": "application/json"},
                json=payload,
                verify=False,
                timeout=30,
            )
            response.raise_for_status()
            hits = response.json().get("hits", {}).get("hits", [])
            for hit in hits:
                hit["_query_name"] = query_name
            log(f"Found {len(hits)} hits for '{query_name}' ({target_url})")
            all_hits.extend(hits)
        except Exception as exc:
            log(f"Error fetching '{query_name}' at {target_url}: {exc}")

    transform_hit_indexes(all_hits)
    return all_hits, logs
