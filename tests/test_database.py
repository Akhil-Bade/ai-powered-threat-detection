"""Tests for src/database.py — uses a temporary SQLite file."""
from datetime import datetime

from src.database import init_db, load_alerts, load_events, save_alerts, save_events


def test_save_and_load_events(tmp_path):
    db = str(tmp_path / "test.db")
    init_db(db)
    events = [{
        "timestamp": datetime(2026, 12, 6, 9, 0, 0),
        "user": "alice", "ip": "192.168.1.10",
        "success": True, "service": "sshd", "raw": "test line",
    }]
    assert save_events(events, db) == 1
    loaded = load_events(db)
    assert len(loaded) == 1
    assert loaded.iloc[0]["user"] == "alice"


def test_save_and_load_alerts(tmp_path):
    db = str(tmp_path / "test.db")
    init_db(db)
    alerts = [{
        "timestamp": datetime(2026, 12, 6, 14, 0, 0),
        "ip": "203.0.113.45", "severity": "Critical",
        "message": "test", "rule": "brute_force_10",
    }]
    assert save_alerts(alerts, db) == 1
    loaded = load_alerts(db)
    assert len(loaded) == 1
    assert loaded.iloc[0]["severity"] == "Critical"
