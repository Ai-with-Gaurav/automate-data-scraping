# Google Maps Lead Scraper - Automation Project

## Project Goal
Automated lead generation system that scrapes business data from Google Maps for clients in Taiwan (IT companies, universities, semiconductor firms, etc.). Built as an agentic automation — user commands what to scrape, Claude builds and runs it.

## Architecture

### Approach: Apify Google Maps Scraper (Free Tier)
1. **Apify** — pre-built Google Maps Scraper actor (free tier: $5/month platform credits)
2. **Apify Python client** — trigger scrapes and fetch results programmatically
3. **Website enrichment** — extract emails/socials from business websites post-scrape

### Why Apify
- **Free tier** — $5/month credit is enough for small-to-medium scrapes
- Pre-built Google Maps actor handles pagination, anti-bot, and data extraction out of the box
- No need for Google API keys or billing setup
- Returns structured JSON with all business fields
- Can extract emails directly from business websites (built-in enrichment option)
- No browser automation maintenance needed on our end

## Tech Stack
- **Python 3.11+**
- **apify-client** — official Apify Python SDK
- **httpx + beautifulsoup4** — additional website scraping for email enrichment if needed
- **pandas** — data processing and CSV/Excel export
- **python-dotenv** — environment variable management

## Data Fields Extracted
| Field | Source |
|-------|--------|
| Business name | Apify actor |
| Address | Apify actor |
| Phone | Apify actor |
| Website URL | Apify actor |
| Google Maps URL | Apify actor |
| Rating / Review count | Apify actor |
| Business category | Apify actor |
| Opening hours | Apify actor |
| Lat/Lng | Apify actor |
| Place ID | Apify actor |
| Email | Website enrichment |
| Social media links | Website enrichment |

## Key Design Decisions

### Apify Actor to Use
- **Actor**: `compass/crawler-google-places` (or `apify/google-maps-scraper`)
- Supports search queries, location filters, max results, language settings
- Handles pagination internally — no 60-result limit like the official API

### Search Query Pattern
```
"{industry} in {city}, Taiwan"
```
Examples:
- "IT companies in Taipei, Taiwan"
- "semiconductor companies in Hsinchu, Taiwan"
- "national university in Taiwan"

Use `language=zh-TW` for localized results.

### Geographic Subdivision Strategy
Split searches by Taiwan city to get comprehensive results:
- Major cities: Taipei, New Taipei, Hsinchu, Taichung, Tainan, Kaohsiung
- Special zones: Hsinchu Science Park (semiconductor hub), Nankang Software Park
- Deduplicate results by Place ID after combining

### Free Tier Budget Management
- Apify free tier: $5/month platform credits
- Each Google Maps scraper run costs ~$0.50-2.00 depending on result count
- Keep `maxCrawledPlaces` setting low during testing
- Run larger scrapes strategically to stay within free tier

## Project Structure
```
scraper/
  __init__.py
  apify_scraper.py    # Apify actor trigger + result fetching
  enricher.py         # Website scraping for emails/socials
  dedup.py            # Deduplication by Place ID / phone
  exporter.py         # Export to CSV/Excel/JSON
config/
  cities.py           # Taiwan city/district definitions
  queries.py          # Industry search query templates
main.py               # CLI entry point
.env                  # API keys (git-ignored)
.env.example          # Template for required credentials
requirements.txt      # Python dependencies
output/               # Scraped data exports
```

## Commands Reference (for Claude)
When user says:
- **"scrape {industry} in {city}"** — run Apify actor for that query
- **"scrape all {industry}"** — run across all Taiwan cities with dedup
- **"export results"** — generate CSV/Excel from latest scrape
- **"add city {name}"** — add a new search zone
- **"add industry {name}"** — add a new search query template
- **"enrich emails"** — scrape emails from business websites in results

## Important Notes
- Always deduplicate results before export (Place ID is the unique key)
- Stay within Apify free tier — monitor credit usage
- Store raw Apify results for debugging
- Business names may be in Traditional Chinese — keep both zh-TW and English names when available
- For semiconductor companies, also check Hsinchu Science Park tenant directories
- Never commit `.env` file — it contains API tokens
