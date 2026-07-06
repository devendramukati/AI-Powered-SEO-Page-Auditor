"""SEO validation checks based on scraped page details."""

TITLE_MIN_LEN = 50
TITLE_MAX_LEN = 60
META_DESC_MIN_LEN = 120
META_DESC_MAX_LEN = 160
MIN_WORD_COUNT = 300


def run_seo_checks(page_details: dict) -> dict:
    checks = {}

    title = page_details.get("title")
    if not title:
        checks["title_check"] = {"status": "fail", "message": "Page title is missing."}
    elif not (TITLE_MIN_LEN <= len(title) <= TITLE_MAX_LEN):
        checks["title_check"] = {
            "status": "warning",
            "message": f"Title length is {len(title)} characters; recommended range is "
            f"{TITLE_MIN_LEN}-{TITLE_MAX_LEN}.",
        }
    else:
        checks["title_check"] = {"status": "pass", "message": "Title present and within recommended length."}

    meta_description = page_details.get("meta_description")
    if not meta_description:
        checks["meta_description_check"] = {"status": "fail", "message": "Meta description is missing."}
    elif not (META_DESC_MIN_LEN <= len(meta_description) <= META_DESC_MAX_LEN):
        checks["meta_description_check"] = {
            "status": "warning",
            "message": f"Meta description length is {len(meta_description)} characters; recommended range is "
            f"{META_DESC_MIN_LEN}-{META_DESC_MAX_LEN}.",
        }
    else:
        checks["meta_description_check"] = {
            "status": "pass",
            "message": "Meta description present and within recommended length.",
        }

    h1_tags = page_details.get("h1_tags", [])
    if len(h1_tags) == 0:
        checks["h1_check"] = {"status": "fail", "message": "No H1 tag found on the page."}
    elif len(h1_tags) > 1:
        checks["h1_check"] = {
            "status": "warning",
            "message": f"Found {len(h1_tags)} H1 tags; recommended is exactly one.",
        }
    else:
        checks["h1_check"] = {"status": "pass", "message": "Exactly one H1 tag found."}

    num_images = page_details.get("num_images", 0)
    missing_alt = page_details.get("images_missing_alt", 0)
    if missing_alt > 0:
        checks["alt_text_check"] = {
            "status": "fail",
            "missing_count": missing_alt,
            "total_images": num_images,
            "message": f"{missing_alt} of {num_images} images are missing ALT text.",
        }
    else:
        checks["alt_text_check"] = {
            "status": "pass",
            "missing_count": 0,
            "total_images": num_images,
            "message": "All images have ALT text.",
        }

    word_count = page_details.get("word_count", 0)
    if word_count < MIN_WORD_COUNT:
        checks["word_count_check"] = {
            "status": "warning",
            "word_count": word_count,
            "message": f"Word count is {word_count}; below the recommended minimum of {MIN_WORD_COUNT} words.",
        }
    else:
        checks["word_count_check"] = {
            "status": "pass",
            "word_count": word_count,
            "message": "Word count meets the recommended minimum.",
        }

    return checks
