"""TIE Analyzer — analyzes Time in Engineering for SWE vs Support."""


SKIP_PREFIXES = ("CN=", "gaustav")


def should_skip(author: str) -> bool:
    """Return True if this discussion entry author should be skipped."""
    for prefix in SKIP_PREFIXES:
        if author.startswith(prefix) or author.lower() == prefix.lower():
            return True
    return False


def classify_author(author: str) -> str:
    """Classify an author as 'swe' or 'support'."""
    support_keywords = ["support", "tier", "escalation"]
    if any(kw in author.lower() for kw in support_keywords):
        return "support"
    return "swe"


def analyze_incident(incident: dict) -> dict:
    """Analyze a single incident's discussion entries.

    Returns a dict with SWE hours, support hours, and filtered entries.
    """
    swe_hours = 0.0
    support_hours = 0.0
    filtered_entries = []

    for entry in incident.get("discussion_entries", []):
        author = entry["author"]
        if should_skip(author):
            continue

        role = classify_author(author)
        hours = entry["duration_hours"]

        if role == "swe":
            swe_hours += hours
        else:
            support_hours += hours

        filtered_entries.append({**entry, "role": role})

    return {
        "incident_id": incident["id"],
        "title": incident["title"],
        "severity": incident["severity"],
        "service": incident["service"],
        "status": incident["status"],
        "team_id": incident["team_id"],
        "total_tie_hours": incident["tie_hours"],
        "swe_hours": round(swe_hours, 1),
        "support_hours": round(support_hours, 1),
        "entry_count": len(filtered_entries),
        "entries": filtered_entries,
    }


def analyze_all(incidents: list[dict]) -> dict:
    """Analyze all incidents and produce a summary."""
    results = [analyze_incident(inc) for inc in incidents]

    total_swe = sum(r["swe_hours"] for r in results)
    total_support = sum(r["support_hours"] for r in results)
    total_tie = sum(r["total_tie_hours"] for r in results)

    return {
        "incidents": results,
        "summary": {
            "total_incidents": len(results),
            "total_tie_hours": round(total_tie, 1),
            "total_swe_hours": round(total_swe, 1),
            "total_support_hours": round(total_support, 1),
            "swe_pct": round(total_swe / (total_swe + total_support) * 100, 1) if (total_swe + total_support) > 0 else 0,
            "support_pct": round(total_support / (total_swe + total_support) * 100, 1) if (total_swe + total_support) > 0 else 0,
        },
    }
