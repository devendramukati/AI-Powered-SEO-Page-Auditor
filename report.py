"""Assembles and writes the final SEO audit report JSON."""

import json

REPORT_FILENAME = "seo_audit_report.json"


def build_report(url: str, page_details: dict, seo_checks: dict, pagespeed: dict, ai_analysis: dict) -> dict:
    return {
        "url": url,
        "page_details": page_details,
        "seo_checks": seo_checks,
        "pagespeed": {
            "mobile": pagespeed.get("mobile", {}),
            "desktop": pagespeed.get("desktop", {}),
        },
        "ai_analysis": ai_analysis,
    }


def save_report(report: dict, filename: str = REPORT_FILENAME) -> None:
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
