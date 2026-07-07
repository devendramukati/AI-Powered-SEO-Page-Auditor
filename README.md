# AI-Powered SEO Page Auditor

A Python tool that analyzes a webpage and generates a structured SEO audit report using
on-page scraping, Google PageSpeed Insights (Core Web Vitals), and GenAI (OpenAI) analysis.
Available both as a CLI (`main.py`) and as a Streamlit web app (`streamlit_app.py`).

## What it does

1. **Scrapes** the given URL for title, meta description, H1/H2 tags, canonical URL, image
   ALT-text coverage, and word count.
2. **Validates** those signals against basic SEO best practices (title/meta length, H1
   presence, missing ALT text, thin content).
3. **Fetches Core Web Vitals** from the Google PageSpeed Insights API for both mobile and
   desktop (Performance score, LCP, INP/TBT, CLS, FCP, Speed Index).
4. **Sends everything to OpenAI**, which returns structured JSON findings and recommendations
   plus a suggested title and meta description.
5. **Writes `seo_audit_report.json`** with the combined results.

## Setup

### 1. Create a virtual environment and install dependencies

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
```

### 2. Get API keys

- **Google PageSpeed Insights API key**: Go to the [Google Cloud Console](https://console.cloud.google.com/),
  create/select a project, enable the "PageSpeed Insights API", and create an API key under
  Credentials. It's free with a generous quota.
- **OpenAI API key**: Get one from the [OpenAI platform](https://platform.openai.com/api-keys).

### 3. Configure environment variables

Copy `.env.example` to `.env` and fill in your keys:

```bash
copy .env.example .env      # Windows
# cp .env.example .env      # macOS/Linux
```

```
PAGESPEED_API_KEY=your_google_pagespeed_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

## Usage (CLI)

```bash
python main.py https://www.milestoneinternet.com/
```

The tool prints progress as it works through each stage, then writes the final report to
`seo_audit_report.json` in the project root.

## Streamlit App

A browser-based UI for the same pipeline — enter a URL, paste your API keys in the sidebar, and
get results rendered live plus a JSON download, without touching the terminal.

### Run locally

```bash
streamlit run streamlit_app.py
```

This opens the app in your browser. Paste your PageSpeed and OpenAI API keys into the sidebar
(they're used only for that session — never written to disk or logged), enter a homepage URL,
and click **Run Audit**.

### Deploy for free — Streamlit Community Cloud

> **Why not Vercel?** Vercel is a serverless platform: functions run briefly and terminate (10s
> limit on the free tier) and there's no support for the persistent, WebSocket-backed server
> process Streamlit needs to stay connected to each user's session. This is a platform
> limitation, not a config issue, so Vercel isn't a viable host for this app. Streamlit
> Community Cloud is purpose-built for exactly this and is free.

1. Push this repo to GitHub (already done for this project).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, select the `AI-Powered-SEO-Page-Auditor` repo, branch `main`, and set the
   main file path to `streamlit_app.py`.
4. Click **Deploy**. No platform secrets are needed — each visitor enters their own API keys in
   the sidebar at runtime.
5. Share the resulting `*.streamlit.app` URL.

## Output structure

```json
{
  "url": "",
  "page_details": {
    "title": "", "meta_description": "", "h1_tags": [], "h2_tags": [],
    "canonical_url": "", "num_images": 0, "images_missing_alt": 0, "word_count": 0
  },
  "seo_checks": {
    "title_check": {}, "meta_description_check": {}, "h1_check": {},
    "alt_text_check": {}, "word_count_check": {}
  },
  "pagespeed": {
    "mobile": { "performance_score": 0, "lcp": {}, "fcp": {}, "cls": {}, "speed_index": {}, "tbt": {}, "inp": {} },
    "desktop": { "...": "same shape as mobile" }
  },
  "ai_analysis": {
    "technical_seo_findings": [],
    "content_seo_findings": [],
    "core_web_vitals_findings": [],
    "recommended_improvements": [],
    "suggested_meta_description": "",
    "suggested_page_title": ""
  }
}
```

## Notes & limitations

- **INP vs TBT**: Google's field data for Interaction to Next Paint (INP) is only available
  for URLs with enough real-user traffic in the Chrome UX Report. When field data isn't
  available, the report falls back to the lab-measured Total Blocking Time (TBT) metric and
  notes this explicitly (`inp_note`).
- **PageSpeed API rate limits**: The free tier allows a limited number of requests per day/
  100 seconds. Each audit run makes 2 calls (mobile + desktop).
- **AI model/cost**: Defaults to `gpt-4o-mini` for low cost while supporting structured JSON
  output; override via `OPENAI_MODEL` in `.env`.
- **Resilience**: If PageSpeed or the AI call fails for one stage, the tool still produces a
  report with an `"error"` note in that section rather than crashing entirely.
