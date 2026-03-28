"""Deduplication — removes duplicate leads by Place ID or phone number."""


def deduplicate(leads: list[dict]) -> list[dict]:
    """Remove duplicate leads. Uses place_id as primary key, phone as fallback.

    Args:
        leads: List of lead dicts.

    Returns:
        Deduplicated list.
    """
    seen_ids = set()
    seen_phones = set()
    unique = []

    for lead in leads:
        place_id = lead.get("place_id", "")
        phone = lead.get("phone", "").strip()

        # Skip if we've seen this place_id
        if place_id and place_id in seen_ids:
            continue

        # Fallback: skip if same phone number (and no place_id)
        if not place_id and phone and phone in seen_phones:
            continue

        if place_id:
            seen_ids.add(place_id)
        if phone:
            seen_phones.add(phone)

        unique.append(lead)

    removed = len(leads) - len(unique)
    if removed > 0:
        print(f"  Removed {removed} duplicates ({len(unique)} unique leads)")

    return unique
