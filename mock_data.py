"""Mock ICM incident data for TIE Analyzer demo."""

from datetime import datetime, timedelta
import random

TEAM_IDS = [23324, 23325]

def _random_date(start_days_ago=90, end_days_ago=1):
    days = random.randint(end_days_ago, start_days_ago)
    return datetime.now() - timedelta(days=days)


def _generate_discussion_entries(incident_id: int, created_date: datetime):
    """Generate realistic discussion entries for an incident."""
    entries = []
    current = created_date + timedelta(hours=random.randint(1, 4))

    swe_names = ["Alice Johnson", "Bob Smith", "Carlos Diaz", "Dana Lee", "Erik Novak"]
    support_names = ["Support-Tier1", "Support-Tier2", "Support-Escalation"]
    skip_names = ["CN=AutoBot/OU=Services", "CN=MonitorAgent/OU=Ops", "gaustav"]

    actions = [
        ("Investigating root cause", "swe"),
        ("Reproducing the issue in staging", "swe"),
        ("Applied temporary mitigation", "swe"),
        ("Escalated to backend team", "support"),
        ("Customer contacted for more details", "support"),
        ("Collected diagnostic logs", "support"),
        ("Deployed hotfix to canary", "swe"),
        ("Monitoring metrics post-fix", "swe"),
        ("Updated customer on ETA", "support"),
        ("Code review for permanent fix", "swe"),
        ("Merged PR and deployed to prod", "swe"),
        ("Verified fix in production", "swe"),
        ("Closing loop with customer", "support"),
        ("Auto-notification sent", "skip"),
        ("Automated health check passed", "skip"),
    ]

    num_entries = random.randint(8, 20)
    for _ in range(num_entries):
        action_text, role = random.choice(actions)
        if role == "swe":
            author = random.choice(swe_names)
        elif role == "support":
            author = random.choice(support_names)
        else:
            author = random.choice(skip_names)

        duration_hours = round(random.uniform(0.5, 8.0), 1)
        current += timedelta(hours=duration_hours)

        entries.append({
            "timestamp": current.isoformat(),
            "author": author,
            "text": action_text,
            "duration_hours": duration_hours,
        })

    return entries


def generate_mock_incidents(count=10):
    """Generate mock ICM incidents with high TIE."""
    severities = [1, 2, 2, 3, 3, 3]
    services = [
        "Azure Compute", "Azure Storage", "Azure Networking",
        "Azure SQL", "Azure App Service", "Azure Functions",
        "Azure Kubernetes Service", "Azure CDN", "Azure Monitor", "Azure DevOps"
    ]
    titles = [
        "Intermittent 500 errors on API endpoint",
        "High latency on database queries",
        "Memory leak in worker process",
        "SSL certificate rotation failure",
        "Deployment pipeline stuck in pending",
        "DNS resolution failures in region",
        "Disk I/O saturation on node pool",
        "Authentication service timeout",
        "Data replication lag exceeding SLA",
        "Container crash loop in production",
        "Network packet drops between VNets",
        "Auto-scaling not triggering under load",
    ]

    incidents = []
    for i in range(count):
        created = _random_date()
        team_id = random.choice(TEAM_IDS)
        severity = random.choice(severities)
        tie_hours = round(random.uniform(24, 400), 1)

        incident = {
            "id": 100000 + i,
            "title": random.choice(titles),
            "severity": severity,
            "team_id": team_id,
            "service": random.choice(services),
            "created_date": created.isoformat(),
            "status": random.choice(["Active", "Mitigated", "Resolved"]),
            "tie_hours": tie_hours,
            "discussion_entries": _generate_discussion_entries(100000 + i, created),
        }
        incidents.append(incident)

    # Sort by TIE descending
    incidents.sort(key=lambda x: x["tie_hours"], reverse=True)
    return incidents
