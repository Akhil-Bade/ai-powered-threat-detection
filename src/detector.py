"""
detector.py — two kinds of detection, used together.

1) RULES (simple, explainable):
   - 10+ failed logins from one IP in 10 minutes  -> Critical
   - 5+ failed logins from one IP in 10 minutes   -> High
   - Login between 0-5am from an unusual IP       -> Medium
   Rules are easy to explain in an interview. They catch
   the attacks we know about.

2) MACHINE LEARNING (IsolationForest):
   - An unsupervised model: it learns what "normal" looks like
     from the data itself, with no labels. It does NOT need us
     to tell it which IPs are bad.
   - It gives each IP an anomaly score. A high score means
     "this IP looks different from the others".
   - We use contamination=0.1, meaning we expect about 10%
     of IPs to be unusual. random_state=42 makes it repeatable.

Why both? Rules catch known attacks fast. The ML model can
catch unusual behaviour we did not write a rule for.
Neither is perfect — see docs/LIMITATIONS.md.
"""

from datetime import timedelta

import pandas as pd
from sklearn.ensemble import IsolationForest

from .features import FEATURE_COLUMNS, build_ip_features

# IPs that belong to our (fake) office network. Anything else is "unusual".
KNOWN_IPS = {"192.168.1.10", "192.168.1.11", "192.168.1.12", "10.0.0.5"}


def failed_in_window(events, ip, end_time, minutes=10):
    """Count failed logins from one IP in the `minutes` before end_time."""
    start = end_time - timedelta(minutes=minutes)
    count = 0
    for event in events:
        if (
            event["ip"] == ip
            and not event["success"]
            and start <= event["timestamp"] <= end_time
        ):
            count += 1
    return count


def rule_based_alerts(events):
    """Apply the rules. Return a list of alert dicts."""
    alerts = []
    # Look at each IP separately.
    ips = sorted({e["ip"] for e in events})
    for ip in ips:
        ip_events = sorted(
            [e for e in events if e["ip"] == ip],
            key=lambda e: e["timestamp"],
        )
        worst = 0
        worst_time = None
        for event in ip_events:
            if event["success"]:
                continue
            count = failed_in_window(events, ip, event["timestamp"], minutes=10)
            if count > worst:
                worst = count
                worst_time = event["timestamp"]

        if worst >= 10:
            alerts.append({
                "ip": ip, "severity": "Critical",
                "message": f"{worst} failed logins in 10 minutes from {ip} — possible brute-force attack",
                "timestamp": worst_time, "rule": "brute_force_10",
            })
        elif worst >= 5:
            alerts.append({
                "ip": ip, "severity": "High",
                "message": f"{worst} failed logins in 10 minutes from {ip}",
                "timestamp": worst_time, "rule": "brute_force_5",
            })

        # Odd-hour login from an IP we do not recognise.
        night = [e for e in ip_events if 0 <= e["timestamp"].hour <= 5]
        if night and ip not in KNOWN_IPS:
            alerts.append({
                "ip": ip, "severity": "Medium",
                "message": f"Odd-hour login ({len(night)} attempts, 00:00-05:00) from unusual IP {ip}",
                "timestamp": night[0]["timestamp"], "rule": "odd_hour_unusual_ip",
            })
        elif ip not in KNOWN_IPS and 2 <= worst < 5:
            # Only a Low alert if we did NOT already raise High/Critical
            # for this IP — otherwise the same IP gets two alerts.
            alerts.append({
                "ip": ip, "severity": "Low",
                "message": f"Unusual IP {ip} with {worst} failed logins",
                "timestamp": worst_time, "rule": "unusual_ip",
            })
    return alerts


def ml_anomaly_scores(events):
    """
    Run IsolationForest on per-IP features.
    Return a DataFrame with ip + anomaly_score (higher = more suspicious).
    If there are fewer than 3 IPs, the model cannot learn — return an
    empty table instead of crashing.
    """
    features = build_ip_features(events)
    if len(features) < 3:
        return pd.DataFrame(columns=["ip", "anomaly_score"])

    model = IsolationForest(contamination=0.1, random_state=42)
    X = features[FEATURE_COLUMNS]
    model.fit(X)
    # decision_function is high for normal, low for unusual.
    # We flip it, so a high score means "suspicious" — easier to read.
    features = features.copy()
    features["anomaly_score"] = -model.decision_function(X)
    return features[["ip", "anomaly_score"]].sort_values(
        "anomaly_score", ascending=False
    )


def detect_all(events):
    """Run rules + ML. Return (alerts, anomaly_scores_df)."""
    alerts = rule_based_alerts(events)
    scores = ml_anomaly_scores(events)
    # Add a High alert for the single most anomalous IP, if it is
    # not already covered by a rule. This shows the ML working.
    if not scores.empty:
        top_ip = scores.iloc[0]["ip"]
        top_score = float(scores.iloc[0]["anomaly_score"])
        if top_score > 0.05 and not any(a["ip"] == top_ip for a in alerts):
            alerts.append({
                "ip": top_ip, "severity": "High",
                "message": f"ML anomaly score {top_score:.3f} for {top_ip} — behaviour differs from normal IPs",
                "timestamp": None, "rule": "isolation_forest",
            })
    return alerts, scores
