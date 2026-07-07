"""Small shared helpers used by both the CLI (main.py) and the Streamlit app."""


def normalize_url(url: str) -> str:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url
