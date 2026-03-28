"""Apify Google Maps Scraper — uses Apify REST API directly via httpx."""

import os
import time

import httpx
from dotenv import load_dotenv

load_dotenv()

ACTOR_ID = "nwua9Gu5YrADL7ZDj"
BASE_URL = "https://api.apify.com/v2"


def _get_token() -> str:
    token = os.getenv("APIFY_API_TOKEN")
    if not token:
        raise ValueError("APIFY_API_TOKEN not set in .env file")
    return token


def scrape_google_maps(
    search_term: str,
    location: str,
    max_results: int = 100,
    language: str = "en",
    country_code: str = "tw",
) -> list[dict]:
    """Run the Apify Google Maps scraper for a search term in a location.

    Args:
        search_term: What to search, e.g. "IT companies"
        location: Where to search, e.g. "Taipei, Taiwan"
        max_results: Maximum number of places to return.
        language: Language code (en, zh-TW, etc.)
        country_code: Country code for search context.

    Returns:
        List of place dicts with business data.
    """
    token = _get_token()

    run_input = {
        "searchStringsArray": [search_term],
        "locationQuery": location,
        "countryCode": country_code,
        "language": language,
        "maxCrawledPlacesPerSearch": max_results,
        "includeWebResults": False,
        "scrapeDirectories": False,
        "deeperCityScrape": False,
        "onePerQuery": False,
    }

    print(f"  Starting Apify actor for: '{search_term}' in {location}")

    # Start the actor run and wait for it to finish
    response = httpx.post(
        f"{BASE_URL}/acts/{ACTOR_ID}/runs",
        params={"token": token, "waitForFinish": 300},
        json=run_input,
        timeout=360,
    )
    response.raise_for_status()
    run_data = response.json()["data"]

    dataset_id = run_data["defaultDatasetId"]
    status = run_data["status"]

    # If not finished yet, poll until done
    run_id = run_data["id"]
    while status not in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"):
        print(f"  Actor status: {status}, waiting...")
        time.sleep(5)
        poll = httpx.get(
            f"{BASE_URL}/acts/{ACTOR_ID}/runs/{run_id}",
            params={"token": token},
            timeout=30,
        )
        poll.raise_for_status()
        status = poll.json()["data"]["status"]

    if status != "SUCCEEDED":
        print(f"  Actor run failed with status: {status}")
        return []

    # Fetch results from dataset
    items_resp = httpx.get(
        f"{BASE_URL}/datasets/{dataset_id}/items",
        params={"token": token, "format": "json"},
        timeout=60,
    )
    items_resp.raise_for_status()
    items = items_resp.json()

    results = [normalize_result(item) for item in items]
    print(f"  Got {len(results)} results")
    return results


def scrape_multiple(
    search_terms: list[str],
    locations: list[str],
    max_results_per_query: int = 100,
    language: str = "en",
    delay_between: float = 2.0,
) -> list[dict]:
    """Run scraper for multiple search term + location combinations.

    Args:
        search_terms: List of search keywords.
        locations: List of location strings (e.g. ["Taipei, Taiwan"]).
        max_results_per_query: Max results per query.
        language: Language code.
        delay_between: Seconds to wait between runs.

    Returns:
        Combined list of all results (may contain duplicates).
    """
    all_results = []
    pairs = [(term, loc) for term in search_terms for loc in locations]
    total = len(pairs)

    for i, (term, location) in enumerate(pairs):
        print(f"\n[{i + 1}/{total}] Scraping: '{term}' in {location}")
        results = scrape_google_maps(term, location, max_results_per_query, language)
        all_results.extend(results)

        if i < total - 1:
            print(f"  Waiting {delay_between}s before next query...")
            time.sleep(delay_between)

    print(f"\nTotal raw results: {len(all_results)}")
    return all_results


def normalize_result(item: dict) -> dict:
    """Extract and normalize relevant fields from an Apify result item."""
    location = item.get("location") or {}
    return {
        "place_id": item.get("placeId", ""),
        "name": item.get("title", ""),
        "category": item.get("categoryName", ""),
        "address": item.get("address", ""),
        "phone": item.get("phone", ""),
        "website": item.get("website", ""),
        "google_maps_url": item.get("url", ""),
        "rating": item.get("totalScore", ""),
        "review_count": item.get("reviewsCount", 0),
        "latitude": location.get("lat", ""),
        "longitude": location.get("lng", ""),
        "opening_hours": _format_hours(item.get("openingHours", [])),
        "image_url": item.get("imageUrl", ""),
    }


def _format_hours(hours_data) -> str:
    """Format opening hours into a readable string."""
    if not hours_data:
        return ""
    if isinstance(hours_data, list):
        return "; ".join(
            f"{h.get('day', '')}: {h.get('hours', '')}"
            for h in hours_data
            if isinstance(h, dict)
        )
    return str(hours_data)
