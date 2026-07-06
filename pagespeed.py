"""Google PageSpeed Insights API client for Core Web Vitals and performance metrics."""

from typing import Optional

import requests

PSI_ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"

# lighthouseResult.audits key -> report field name
LAB_METRIC_AUDITS = {
    "largest-contentful-paint": "lcp",
    "first-contentful-paint": "fcp",
    "cumulative-layout-shift": "cls",
    "speed-index": "speed_index",
    "total-blocking-time": "tbt",
}


def _extract_lab_metrics(lighthouse_result: dict) -> dict:
    audits = lighthouse_result.get("audits", {})
    metrics = {}
    for audit_key, field_name in LAB_METRIC_AUDITS.items():
        audit = audits.get(audit_key)
        if audit:
            metrics[field_name] = {
                "display_value": audit.get("displayValue"),
                "numeric_value": audit.get("numericValue"),
            }
        else:
            metrics[field_name] = None
    return metrics


def _extract_field_inp(loading_experience: dict) -> Optional[dict]:
    metrics = loading_experience.get("metrics", {}) if loading_experience else {}
    inp = metrics.get("INTERACTION_TO_NEXT_PAINT") or metrics.get("EXPERIMENTAL_INTERACTION_TO_NEXT_PAINT")
    if not inp:
        return None
    return {
        "percentile": inp.get("percentile"),
        "category": inp.get("category"),
    }


def fetch_pagespeed(url: str, strategy: str, api_key: str) -> dict:
    params = {
        "url": url,
        "strategy": strategy,
        "key": api_key,
        "category": "performance",
    }
    response = requests.get(PSI_ENDPOINT, params=params, timeout=60)
    response.raise_for_status()
    data = response.json()

    lighthouse_result = data.get("lighthouseResult", {})
    performance_score = None
    perf_category = lighthouse_result.get("categories", {}).get("performance")
    if perf_category and perf_category.get("score") is not None:
        performance_score = round(perf_category["score"] * 100, 2)

    lab_metrics = _extract_lab_metrics(lighthouse_result)
    field_inp = _extract_field_inp(data.get("loadingExperience", {}))

    result = {
        "performance_score": performance_score,
        "lcp": lab_metrics["lcp"],
        "fcp": lab_metrics["fcp"],
        "cls": lab_metrics["cls"],
        "speed_index": lab_metrics["speed_index"],
        "tbt": lab_metrics["tbt"],
        "inp": field_inp,
    }
    if field_inp is None:
        result["inp_note"] = (
            "Field data for Interaction to Next Paint (INP) was not available for this URL; "
            "Total Blocking Time (TBT) lab metric is reported instead as a proxy."
        )
    return result


def fetch_pagespeed_both(url: str, api_key: str) -> dict:
    result = {}
    for strategy in ("mobile", "desktop"):
        try:
            result[strategy] = fetch_pagespeed(url, strategy, api_key)
        except requests.exceptions.RequestException as exc:
            result[strategy] = {"error": str(exc)}
        except (KeyError, ValueError) as exc:
            result[strategy] = {"error": f"Failed to parse PageSpeed response: {exc}"}
    return result
