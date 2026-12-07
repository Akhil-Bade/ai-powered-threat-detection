"""Tests for src/alerts.py."""
from src.alerts import count_by_severity, sort_alerts


def test_sort_alerts_worst_first():
    alerts = [
        {"severity": "Low", "ip": "1.1.1.1"},
        {"severity": "Critical", "ip": "2.2.2.2"},
        {"severity": "High", "ip": "3.3.3.3"},
    ]
    ordered = sort_alerts(alerts)
    assert [a["severity"] for a in ordered] == ["Critical", "High", "Low"]


def test_count_by_severity():
    alerts = [{"severity": "Critical"}, {"severity": "High"}, {"severity": "High"}]
    assert count_by_severity(alerts) == {"Critical": 1, "High": 2, "Medium": 0, "Low": 0}
