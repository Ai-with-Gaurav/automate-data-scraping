"""Website enricher — scrapes emails and social media links from business websites."""

import re

import httpx
from bs4 import BeautifulSoup

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

SOCIAL_PATTERNS = {
    "facebook": re.compile(r"https?://(?:www\.)?facebook\.com/[^\s\"'<>]+"),
    "linkedin": re.compile(r"https?://(?:www\.)?linkedin\.com/[^\s\"'<>]+"),
    "twitter": re.compile(r"https?://(?:www\.)?(?:twitter|x)\.com/[^\s\"'<>]+"),
    "instagram": re.compile(r"https?://(?:www\.)?instagram\.com/[^\s\"'<>]+"),
}

# Emails to ignore (common false positives)
JUNK_EMAILS = {"example@example.com", "email@example.com", "your@email.com"}


def enrich_leads(leads: list[dict], timeout: float = 10.0) -> list[dict]:
    """Enrich a list of leads by scraping their websites for emails and socials.

    Args:
        leads: List of lead dicts (must have 'website' key).
        timeout: HTTP request timeout in seconds.

    Returns:
        Same list with 'email' and 'social_links' fields added.
    """
    total = len([l for l in leads if l.get("website")])
    processed = 0

    for lead in leads:
        website = lead.get("website", "")
        if not website:
            lead["email"] = ""
            lead["social_links"] = ""
            continue

        processed += 1
        print(f"  Enriching [{processed}/{total}]: {website}")

        try:
            data = scrape_website(website, timeout)
            lead["email"] = "; ".join(data["emails"]) if data["emails"] else ""
            lead["social_links"] = "; ".join(
                f"{k}: {v}" for k, v in data["socials"].items()
            ) if data["socials"] else ""
        except Exception as e:
            print(f"    Failed: {e}")
            lead["email"] = ""
            lead["social_links"] = ""

    return leads


def scrape_website(url: str, timeout: float = 10.0) -> dict:
    """Scrape a single website for emails and social media links.

    Returns:
        Dict with 'emails' (set) and 'socials' (dict).
    """
    if not url.startswith("http"):
        url = "https://" + url

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    resp = httpx.get(url, headers=headers, timeout=timeout, follow_redirects=True)
    resp.raise_for_status()
    html = resp.text

    emails = set(EMAIL_REGEX.findall(html)) - JUNK_EMAILS
    socials = {}
    for platform, pattern in SOCIAL_PATTERNS.items():
        match = pattern.search(html)
        if match:
            socials[platform] = match.group(0)

    # Also check contact/about pages for more emails
    soup = BeautifulSoup(html, "html.parser")
    contact_links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].lower()
        if any(word in href for word in ["contact", "about"]):
            if href.startswith("http"):
                contact_links.append(href)
            elif href.startswith("/"):
                base = f"{resp.url.scheme}://{resp.url.host}"
                contact_links.append(base + href)

    for link in contact_links[:2]:  # max 2 extra pages
        try:
            sub_resp = httpx.get(
                link, headers=headers, timeout=timeout, follow_redirects=True
            )
            sub_html = sub_resp.text
            emails |= set(EMAIL_REGEX.findall(sub_html)) - JUNK_EMAILS
        except Exception:
            pass

    return {"emails": emails, "socials": socials}
