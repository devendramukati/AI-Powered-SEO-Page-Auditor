"""Streamlit UI for the AI-Powered SEO Page Auditor.

Run locally:
    streamlit run streamlit_app.py
"""

import json

import streamlit as st

from ai_analysis import generate_ai_analysis
from pagespeed import fetch_pagespeed_both
from report import build_report
from scraper import scrape_page
from seo_checks import run_seo_checks
from utils import normalize_url

STATUS_RENDERER = {
    "pass": st.success,
    "warning": st.warning,
    "fail": st.error,
}

st.set_page_config(page_title="AI-Powered SEO Page Auditor", layout="wide")

if "report" not in st.session_state:
    st.session_state.report = None

with st.sidebar:
    st.header("API Keys")
    pagespeed_api_key = st.text_input("Google PageSpeed API Key", type="password")
    openai_api_key = st.text_input("OpenAI API Key", type="password")
    openai_model = st.text_input("OpenAI Model", value="gpt-4o-mini")
    st.caption(
        "Keys are used only for this browser session to call the respective APIs directly. "
        "They are never stored or logged."
    )

st.title("AI-Powered SEO Page Auditor")
st.write("Analyze a homepage's on-page SEO, Core Web Vitals, and get AI-generated recommendations.")

url_input = st.text_input("Homepage URL", placeholder="https://www.example.com/")
run_clicked = st.button("Run Audit", type="primary")

if run_clicked:
    if not pagespeed_api_key or not openai_api_key:
        st.error("Please enter both the PageSpeed API Key and the OpenAI API Key in the sidebar.")
        st.stop()
    if not url_input.strip():
        st.error("Please enter a homepage URL.")
        st.stop()

    url = normalize_url(url_input.strip())
    page_details = None
    seo_checks = None
    pagespeed = {}
    ai_analysis = {}

    with st.status("Scraping page...", expanded=False) as status:
        try:
            page_details = scrape_page(url)
            status.update(label="Page scraped successfully.", state="complete")
        except Exception as exc:  # noqa: BLE001
            status.update(label=f"Failed to scrape page: {exc}", state="error")
            st.stop()

    with st.status("Running SEO checks...", expanded=False) as status:
        seo_checks = run_seo_checks(page_details)
        status.update(label="SEO checks complete.", state="complete")

    with st.status("Fetching PageSpeed Insights (mobile + desktop)...", expanded=False) as status:
        try:
            pagespeed = fetch_pagespeed_both(url, pagespeed_api_key)
            status.update(label="PageSpeed Insights fetched.", state="complete")
        except Exception as exc:  # noqa: BLE001
            status.update(label=f"PageSpeed Insights failed: {exc}", state="error")

    with st.status("Running GenAI analysis...", expanded=False) as status:
        try:
            ai_analysis = generate_ai_analysis(
                url, page_details, seo_checks, pagespeed, openai_api_key, openai_model
            )
            status.update(label="AI analysis complete.", state="complete")
        except Exception as exc:  # noqa: BLE001
            ai_analysis = {"error": str(exc)}
            status.update(label=f"AI analysis failed: {exc}", state="error")

    st.session_state.report = build_report(url, page_details, seo_checks, pagespeed, ai_analysis)

report = st.session_state.report

if report:
    tabs = st.tabs(["Page Details", "SEO Checks", "Core Web Vitals", "AI Analysis"])

    with tabs[0]:
        pd = report["page_details"]
        st.subheader("Page Details")
        st.write(f"**Title:** {pd.get('title') or '—'}")
        st.write(f"**Meta Description:** {pd.get('meta_description') or '—'}")
        st.write(f"**Canonical URL:** {pd.get('canonical_url') or '—'}")
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Images", pd.get("num_images", 0))
        col2.metric("Images Missing ALT", pd.get("images_missing_alt", 0))
        col3.metric("Word Count", pd.get("word_count", 0))
        st.write("**H1 Tags:**", pd.get("h1_tags") or [])
        st.write("**H2 Tags:**", pd.get("h2_tags") or [])

    with tabs[1]:
        st.subheader("SEO Checks")
        for check_name, check in report["seo_checks"].items():
            renderer = STATUS_RENDERER.get(check.get("status"), st.info)
            renderer(f"**{check_name.replace('_', ' ').title()}**: {check.get('message')}")

    with tabs[2]:
        st.subheader("Core Web Vitals")
        mobile_col, desktop_col = st.columns(2)
        for col, strategy in ((mobile_col, "mobile"), (desktop_col, "desktop")):
            data = report["pagespeed"].get(strategy, {})
            with col:
                st.markdown(f"### {strategy.title()}")
                if "error" in data:
                    st.error(data["error"])
                    continue
                st.metric("Performance Score", data.get("performance_score"))
                for metric_key, label in [
                    ("lcp", "Largest Contentful Paint"),
                    ("fcp", "First Contentful Paint"),
                    ("cls", "Cumulative Layout Shift"),
                    ("speed_index", "Speed Index"),
                    ("tbt", "Total Blocking Time"),
                ]:
                    metric = data.get(metric_key)
                    st.metric(label, metric.get("display_value") if metric else "—")
                inp = data.get("inp")
                if inp:
                    st.metric("INP (field data)", f"{inp.get('percentile')} ms ({inp.get('category')})")
                if data.get("inp_note"):
                    st.caption(data["inp_note"])

    with tabs[3]:
        st.subheader("AI Analysis")
        ai = report["ai_analysis"]
        if "error" in ai:
            st.error(ai["error"])
        else:
            st.markdown("#### Suggested Page Title")
            st.info(ai.get("suggested_page_title", "—"))
            st.markdown("#### Suggested Meta Description")
            st.info(ai.get("suggested_meta_description", "—"))
            for section_key, section_label in [
                ("technical_seo_findings", "Technical SEO Findings"),
                ("content_seo_findings", "Content SEO Findings"),
                ("core_web_vitals_findings", "Core Web Vitals Findings"),
                ("recommended_improvements", "Recommended Improvements"),
            ]:
                st.markdown(f"#### {section_label}")
                for item in ai.get(section_key, []):
                    st.markdown(f"- {item}")

    st.divider()
    st.download_button(
        "Download seo_audit_report.json",
        data=json.dumps(report, indent=2, ensure_ascii=False),
        file_name="seo_audit_report.json",
        mime="application/json",
    )
