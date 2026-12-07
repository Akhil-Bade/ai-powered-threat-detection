"""Tests for src/detector.py — safe simulated events, no real attacks."""
from datetime import datetime, timedelta

from src.detector import detect_all, ml_anomaly_scores, rule_based_alerts


def _event(minutes, user, ip, success):
    return {
        "timestamp": datetime(2026, 12, 6, 14, 0, 0) + timedelta(minutes=minutes),
        "user": user, "ip": ip, "success": success,
        "service": "sshd", "raw": "test",
    }


def test_brute_force_triggers_critical():
    # 12 failed logins in 10 minutes from one IP.
    events = [_event(i, "root", "203.0.113.45", False) for i in range(12)]
    alerts, _ = detect_all(events)
    assert any(a["severity"] == "Critical" for a in alerts)


def test_normal_login_does_not_alert():
    events = [
        _event(0, "alice", "192.168.1.10", True),
        _event(5, "alice", "192.168.1.10", True),
        _event(10, "bob", "192.168.1.11", True),
    ]
    alerts, _ = detect_all(events)
    # Normal daytime logins from known IPs should not create Critical/High alerts.
    assert not any(a["severity"] in ("Critical", "High") for a in alerts)


def test_odd_hour_unusual_ip_triggers_medium():
    events = [_event(0, "alice", "198.51.100.23", False)]
    # Move the event to 3am.
    events[0]["timestamp"] = datetime(2026, 12, 6, 3, 5, 0)
    alerts, _ = detect_all(events)
    assert any(a["severity"] == "Medium" for a in alerts)


def test_ml_scores_return_a_table():
    # Build 4 IPs with different behaviour so IsolationForest can run.
    events = []
    for ip, fails in [("192.168.1.10", 1), ("192.168.1.11", 1), ("192.168.1.12", 2), ("203.0.113.45", 20)]:
        for i in range(fails):
            events.append(_event(i, "root", ip, False))
        events.append(_event(30, "alice", ip, True))
    scores = ml_anomaly_scores(events)
    assert not scores.empty
    assert "anomaly_score" in scores.columns
    # The brute-force IP should be the most anomalous.
    assert scores.iloc[0]["ip"] == "203.0.113.45"
