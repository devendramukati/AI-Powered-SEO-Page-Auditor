# AI-Powered SEO Page Auditor

A Python CLI tool that analyzes a webpage and generates a structured SEO audit report using
on-page scraping, Google PageSpeed Insights (Core Web Vitals), and GenAI (OpenAI) analysis.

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

## Usage

```bash
python main.py https://www.milestoneinternet.com/
```

The tool prints progress as it works through each stage, then writes the final report to
`seo_audit_report.json` in the project root.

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
