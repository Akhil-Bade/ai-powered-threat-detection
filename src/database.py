"""
database.py — store events and alerts in SQLite.

SQLite is a single file (data/security.db). No server to install,
which is why it is a good choice for a portfolio project.
Two tables:
  events — one row per parsed log line
  alerts — one row per alert the detector creates
"""

import sqlite3

import pandas as pd


def get_connection(db_path="data/security.db"):
    """Open a SQLite connection."""
    return sqlite3.connect(db_path)


def init_db(db_path="data/security.db"):
    """Create the tables if they do not exist yet."""
    conn = get_connection(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            user TEXT NOT NULL,
            ip TEXT NOT NULL,
            success INTEGER NOT NULL,
            service TEXT NOT NULL,
            raw TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            ip TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL,
            rule TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_events(events, db_path="data/security.db"):
    """Save a list of parsed events. Return how many were saved."""
    init_db(db_path)
    conn = get_connection(db_path)
    conn.execute("DELETE FROM events")
    conn.execute("DELETE FROM alerts")
    for event in events:
        conn.execute(
            "INSERT INTO events (timestamp, user, ip, success, service, raw)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (
                event["timestamp"].isoformat(),
                event["user"],
                event["ip"],
                1 if event["success"] else 0,
                event["service"],
                event["raw"],
            ),
        )
    conn.commit()
    conn.close()
    return len(events)


def save_alerts(alerts, db_path="data/security.db"):
    """Save alerts. Return how many were saved."""
    init_db(db_path)
    conn = get_connection(db_path)
    for alert in alerts:
        conn.execute(
            "INSERT INTO alerts (timestamp, ip, severity, message, rule)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                alert["timestamp"].isoformat() if alert.get("timestamp") else None,
                alert["ip"],
                alert["severity"],
                alert["message"],
                alert.get("rule", ""),
            ),
        )
    conn.commit()
    conn.close()
    return len(alerts)


def load_events(db_path="data/security.db"):
    """Load all events as a DataFrame, newest last."""
    conn = get_connection(db_path)
    try:
        df = pd.read_sql_query(
            "SELECT * FROM events ORDER BY timestamp", conn
        )
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df


def load_alerts(db_path="data/security.db"):
    """Load all alerts as a DataFrame."""
    conn = get_connection(db_path)
    try:
        df = pd.read_sql_query(
            "SELECT * FROM alerts ORDER BY id", conn
        )
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df
