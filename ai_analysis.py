"""GenAI-powered SEO analysis using OpenAI, producing structured JSON output."""

import json

from openai import OpenAI

REQUIRED_KEYS = [
    "technical_seo_findings",
    "content_seo_findings",
    "core_web_vitals_findings",
    "recommended_improvements",
    "suggested_meta_description",
    "suggested_page_title",
]

SYSTEM_PROMPT = (
    "You are an expert SEO consultant and web performance analyst. You will be given "
    "scraped on-page data, automated SEO checks, and Google PageSpeed Insights (Core Web "
    "Vitals) results for a webpage. Analyze all of this data and respond with ONLY a JSON "
    "object containing exactly these keys:\n"
    "- technical_seo_findings: array of strings, technical SEO issues/observations "
    "(canonical tag, indexability, structural issues)\n"
    "- content_seo_findings: array of strings, content-related issues/observations "
    "(title, meta description, headings, word count, keyword relevance)\n"
    "- core_web_vitals_findings: array of strings, findings about performance/CWV metrics "
    "for mobile and desktop\n"
    "- recommended_improvements: array of strings, prioritized actionable recommendations\n"
    "- suggested_meta_description: string, a new SEO-optimized meta description (120-160 chars)\n"
    "- suggested_page_title: string, a new SEO-optimized page title (50-60 chars)\n"
    "Do not include any text outside the JSON object."
)


def _build_user_prompt(url: str, page_details: dict, seo_checks: dict, pagespeed: dict) -> str:
    payload = {
        "url": url,
        "page_details": page_details,
        "seo_checks": seo_checks,
        "pagespeed": pagespeed,
    }
    return (
        "Analyze the following SEO audit data and return the structured JSON described in "
        "the system prompt:\n\n" + json.dumps(payload, indent=2, ensure_ascii=False)
    )


def _call_openai(client: OpenAI, model: str, user_prompt: str, extra_instruction: str = "") -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt + extra_instruction},
    ]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    return response.choices[0].message.content


def generate_ai_analysis(url: str, page_details: dict, seo_checks: dict, pagespeed: dict,
                          api_key: str, model: str = "gpt-4o-mini") -> dict:
    client = OpenAI(api_key=api_key)
    user_prompt = _build_user_prompt(url, page_details, seo_checks, pagespeed)

    try:
        raw = _call_openai(client, model, user_prompt)
        parsed = json.loads(raw)
    except Exception:  # noqa: BLE001 - broad fallback for API/parse errors, retried below
        try:
            raw = _call_openai(
                client, model, user_prompt,
                extra_instruction="\n\nReturn ONLY valid JSON with exactly the required keys.",
            )
            parsed = json.loads(raw)
        except Exception as retry_exc:  # noqa: BLE001
            return {"error": f"AI analysis failed: {retry_exc}"}

    missing = [key for key in REQUIRED_KEYS if key not in parsed]
    if missing:
        parsed["_warning"] = f"AI response was missing expected keys: {missing}"

    return parsed
