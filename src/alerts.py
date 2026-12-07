"""
alerts.py — severity levels and a small helper to sort alerts.

Severity, worst first:
  Critical — act now (brute force, 10+ failures in 10 minutes)
  High     — investigate today (5+ failures, or high ML score)
  Medium   — check soon (odd-hour login from an unusual IP)
  Low      — note it (unusual IP, a few failures)

The detector creates the alerts. This file only orders them
and gives the dashboard a simple summary.
"""

SEVERITY_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}


def sort_alerts(alerts):
    """Sort alerts worst-severity first."""
    return sorted(alerts, key=lambda a: SEVERITY_ORDER.get(a["severity"], 99))


def count_by_severity(alerts):
    """Return a dict like {"Critical": 1, "High": 0, ...}."""
    counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    for alert in alerts:
        if alert["severity"] in counts:
            counts[alert["severity"]] += 1
    return counts
