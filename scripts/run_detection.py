"""
Run detection on the command line (no dashboard needed):
    python scripts/generate_sample_data.py
    python scripts/run_detection.py

Steps: parse log -> save to SQLite -> run rules + ML -> save alerts -> print a summary.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.alerts import count_by_severity
from src.database import load_alerts, save_alerts, save_events
from src.detector import detect_all
from src.log_parser import parse_file


def main():
    events, skipped = parse_file("data/sample_auth.log")
    print(f"Parsed {len(events)} events, skipped {skipped} lines")
    save_events(events)
    print(f"Saved {len(events)} events to data/security.db")

    alerts, scores = detect_all(events)
    save_alerts(alerts)
    print(f"Created {len(alerts)} alerts: {count_by_severity(alerts)}")
    for alert in alerts:
        print(f"  [{alert['severity']}] {alert['ip']} — {alert['message']}")
    print("\nTop anomaly scores (IsolationForest, higher = more suspicious):")
    print(scores.to_string(index=False))
    print("\nDone. Open the dashboard with: streamlit run app.py")


if __name__ == "__main__":
    main()
