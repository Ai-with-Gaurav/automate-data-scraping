"""Google Maps Lead Scraper — CLI entry point.

Usage:
    python main.py scrape "IT companies" --city Taipei
    python main.py scrape "semiconductor" --all-cities
    python main.py scrape "national university" --all-cities --enrich
    python main.py scrape "marketing agency" --city Kaohsiung --max 50 --format excel
"""

import argparse
import sys

from config.cities import ALL_LOCATIONS, SPECIAL_ZONES, TAIWAN_CITIES
from config.queries import INDUSTRIES, get_locations, get_search_terms
from scraper.apify_scraper import scrape_multiple
from scraper.dedup import deduplicate
from scraper.enricher import enrich_leads
from scraper.exporter import export_csv, export_excel, export_json


def main():
    parser = argparse.ArgumentParser(
        description="Scrape business leads from Google Maps via Apify"
    )
    subparsers = parser.add_subparsers(dest="command")

    # --- scrape command ---
    scrape_parser = subparsers.add_parser("scrape", help="Scrape leads from Google Maps")
    scrape_parser.add_argument(
        "industry",
        help=(
            "Industry to search. Use a predefined key "
            f"({', '.join(INDUSTRIES.keys())}) or any custom search term."
        ),
    )
    scrape_parser.add_argument(
        "--city", type=str, default=None,
        help="Single city to search in (default: Taipei)",
    )
    scrape_parser.add_argument(
        "--all-cities", action="store_true",
        help="Search across all Taiwan cities",
    )
    scrape_parser.add_argument(
        "--include-special-zones", action="store_true",
        help="Include science parks and special zones",
    )
    scrape_parser.add_argument(
        "--max", type=int, default=100, dest="max_results",
        help="Max results per query (default: 100)",
    )
    scrape_parser.add_argument(
        "--lang", type=str, default="en",
        help="Language: en, zh-TW (default: en)",
    )
    scrape_parser.add_argument(
        "--enrich", action="store_true",
        help="Enrich leads with emails from business websites",
    )
    scrape_parser.add_argument(
        "--format", type=str, default="csv", choices=["csv", "excel", "json"],
        help="Export format (default: csv)",
    )

    # --- list command ---
    list_parser = subparsers.add_parser("list", help="List available options")
    list_parser.add_argument(
        "what", choices=["industries", "cities"],
        help="What to list",
    )

    args = parser.parse_args()

    if args.command == "list":
        handle_list(args)
    elif args.command == "scrape":
        handle_scrape(args)
    else:
        parser.print_help()


def handle_list(args):
    if args.what == "industries":
        print("\nPre-defined industries:")
        for key, keywords in INDUSTRIES.items():
            print(f"  {key}: {', '.join(keywords)}")
        print("\nYou can also use any custom search term.")
    elif args.what == "cities":
        print("\nTaiwan cities:")
        for city in TAIWAN_CITIES:
            print(f"  - {city}")
        print("\nSpecial zones:")
        for zone in SPECIAL_ZONES:
            print(f"  - {zone}")


def handle_scrape(args):
    # Determine locations
    if args.all_cities and args.include_special_zones:
        cities = ALL_LOCATIONS
    elif args.all_cities:
        cities = TAIWAN_CITIES
    elif args.city:
        cities = [args.city]
    else:
        cities = ["Taipei"]

    locations = get_locations(cities)
    search_terms = get_search_terms(args.industry)

    total_queries = len(search_terms) * len(locations)

    print(f"\n{'='*60}")
    print(f"Google Maps Lead Scraper")
    print(f"{'='*60}")
    print(f"Industry: {args.industry}")
    print(f"Search terms: {', '.join(search_terms)}")
    print(f"Locations: {', '.join(cities)}")
    print(f"Total queries: {total_queries}")
    print(f"Max results per query: {args.max_results}")
    print(f"Language: {args.lang}")
    print(f"Enrich emails: {args.enrich}")
    print(f"Export format: {args.format}")
    print(f"{'='*60}\n")

    # Step 1: Scrape
    print("[1/4] Scraping Google Maps...")
    raw_results = scrape_multiple(
        search_terms, locations, args.max_results, args.lang
    )

    if not raw_results:
        print("\nNo results found. Try different search terms or locations.")
        sys.exit(0)

    # Step 2: Deduplicate
    print("\n[2/4] Deduplicating results...")
    leads = deduplicate(raw_results)

    # Step 3: Enrich (optional)
    if args.enrich:
        print("\n[3/4] Enriching leads with emails...")
        leads = enrich_leads(leads)
    else:
        print("\n[3/4] Skipping email enrichment (use --enrich to enable)")
        for lead in leads:
            lead["email"] = ""
            lead["social_links"] = ""

    # Step 4: Export
    print(f"\n[4/4] Exporting to {args.format}...")
    prefix = f"leads_{args.industry.replace(' ', '_')}"

    if args.format == "csv":
        filepath = export_csv(leads, prefix)
    elif args.format == "excel":
        filepath = export_excel(leads, prefix)
    else:
        filepath = export_json(leads, prefix)

    print(f"\nDone! {len(leads)} leads saved to: {filepath}")


if __name__ == "__main__":
    main()
