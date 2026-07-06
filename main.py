"""CLI entrypoint: AI-Powered SEO Page Auditor.

Usage:
    python main.py <url>
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from scraper import scrape_page
from seo_checks import run_seo_checks
from pagespeed import fetch_pagespeed_both
from ai_analysis import generate_ai_analysis
from report import build_report, save_report


def normalize_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def main() -> int:
    parser = argparse.ArgumentParser(description="AI-Powered SEO Page Auditor")
    parser.add_argument("url", help="Homepage URL to audit, e.g. https://www.example.com/")
    args = parser.parse_args()

    load_dotenv()
    pagespeed_api_key = os.getenv("PAGESPEED_API_KEY")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    if not pagespeed_api_key:
        print("ERROR: PAGESPEED_API_KEY is not set. Add it to your .env file.", file=sys.stderr)
        return 1
    if not openai_api_key:
        print("ERROR: OPENAI_API_KEY is not set. Add it to your .env file.", file=sys.stderr)
        return 1

    url = normalize_url(args.url)

    print(f"Scraping page: {url}")
    try:
        page_details = scrape_page(url)
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: Failed to scrape page: {exc}", file=sys.stderr)
        return 1

    print("Running SEO checks...")
    seo_checks = run_seo_checks(page_details)

    print("Fetching PageSpeed Insights (mobile + desktop)... this may take a minute.")
    pagespeed = fetch_pagespeed_both(url, pagespeed_api_key)

    print("Running GenAI analysis...")
    ai_analysis = generate_ai_analysis(url, page_details, seo_checks, pagespeed, openai_api_key, openai_model)

    report = build_report(url, page_details, seo_checks, pagespeed, ai_analysis)
    save_report(report)
    print("Report saved to seo_audit_report.json")

    return 0


if __name__ == "__main__":
    sys.exit(main())
