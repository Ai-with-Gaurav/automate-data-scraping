"""Industry search query templates."""

# Pre-defined industry categories
INDUSTRIES = {
    "it": [
        "IT companies",
        "software companies",
        "technology companies",
        "cloud services companies",
        "IT consulting",
    ],
    "semiconductor": [
        "semiconductor companies",
        "chip manufacturing",
        "integrated circuit companies",
        "electronics manufacturing",
    ],
    "university": [
        "national university",
        "university",
        "college",
    ],
    "manufacturing": [
        "manufacturing companies",
        "factory",
        "industrial companies",
    ],
    "marketing": [
        "marketing agency",
        "digital marketing companies",
        "advertising agency",
    ],
}


def get_search_terms(industry: str) -> list[str]:
    """Get search term keywords for an industry.

    Args:
        industry: Key from INDUSTRIES dict, or a custom search term.

    Returns:
        List of search term strings.
    """
    return INDUSTRIES.get(industry.lower(), [industry])


def get_locations(cities: list[str]) -> list[str]:
    """Convert city names to full location strings.

    Args:
        cities: List of city/zone names.

    Returns:
        List of location strings like "Taipei, Taiwan".
    """
    return [f"{city}, Taiwan" for city in cities]
