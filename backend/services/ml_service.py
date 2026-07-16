"""ML analytics: TF-IDF + DBSCAN + IsolationForest."""
from __future__ import annotations

import json
from typing import Any

import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.ensemble import IsolationForest
from sklearn.feature_extraction.text import TfidfVectorizer

from backend.services.helpers import get_nested_value


def analyze_hits(all_hits: list) -> dict[str, Any]:
    if not all_hits:
        return {
            "ml_clusters": {},
            "ml_cluster_keywords": {},
            "ml_anomalies": [],
            "ml_anomaly_scores": [],
            "top_entities": {},
        }

    log_texts = [json.dumps(hit.get("_source", {}), sort_keys=True) for hit in all_hits]
    vectorizer = TfidfVectorizer(stop_words="english", max_features=1000)
    X = vectorizer.fit_transform(log_texts)
    feature_names = vectorizer.get_feature_names_out()

    dbscan = DBSCAN(eps=0.5, min_samples=5)
    clusters = dbscan.fit_predict(X)

    cluster_map: dict[str, list] = {}
    cluster_keywords: dict[str, str] = {}
    df_tfidf = pd.DataFrame(X.toarray(), columns=feature_names)
    df_tfidf["__cluster_label__"] = clusters

    for label in set(clusters):
        indices = [i for i, x in enumerate(clusters) if x == label]
        # Keep compact summaries for API (not full hit dumps for huge clusters)
        samples = [all_hits[i].get("_source", {}) for i in indices[:20]]
        cluster_map[str(label)] = {
            "count": len(indices),
            "samples": samples,
        }
        if label != -1:
            subset = df_tfidf[df_tfidf["__cluster_label__"] == label].drop(columns=["__cluster_label__"])
            mean_tfidf = subset.mean(axis=0)
            top_numeric_indices = mean_tfidf.argsort()[-5:][::-1]
            if hasattr(top_numeric_indices, "values"):
                top_numeric_indices = top_numeric_indices.values
            top_words = [feature_names[i] for i in top_numeric_indices]
            cluster_keywords[str(label)] = ", ".join(top_words)
        else:
            cluster_keywords[str(label)] = "Random Noise / Outliers"

    iso_forest = IsolationForest(contamination=0.05, random_state=42)
    matrix = X.toarray()
    anomalies = iso_forest.fit_predict(matrix)
    anomaly_scores = iso_forest.decision_function(matrix)
    anomaly_indices = [i for i, x in enumerate(anomalies) if x == -1]
    detected_anomalies = [all_hits[i].get("_source", {}) for i in anomaly_indices[:50]]
    detected_scores = [float(anomaly_scores[i]) for i in anomaly_indices[:50]]

    return {
        "ml_clusters": cluster_map,
        "ml_cluster_keywords": cluster_keywords,
        "ml_anomalies": detected_anomalies,
        "ml_anomaly_scores": detected_scores,
        "top_entities": top_entities(all_hits),
    }


def top_entities(hits: list) -> dict[str, list[dict[str, Any]]]:
    potential_fields = {
        "Agent Name": "agent.name",
        "Hostname": "host.name",
        "Computer Name": "winlog.computer_name",
        "User Name": "user.name",
        "O365 User": "data.office365.UserId",
        "Source IP": "source.ip",
        "Destination IP": "destination.ip",
    }
    from collections import Counter

    result = {}
    for label, field_path in potential_fields.items():
        values = [get_nested_value(h.get("_source", {}), field_path) for h in hits]
        cleaned = [str(v) for v in values if v]
        if not cleaned:
            continue
        counted = Counter(cleaned).most_common(10)
        result[label] = [{"value": k, "count": v} for k, v in counted]
    return result
