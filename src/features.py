"""
features.py — turn raw login events into numbers a model can use.

A machine-learning model cannot read text like "Failed password".
It needs numbers. So for each IP address we calculate:

- total_attempts: how many logins came from this IP
- failed_count: how many of them failed
- failure_rate: failed / total (0.0 to 1.0)
- distinct_users: how many different usernames were tried
  (a brute-force attacker tries root, admin, test, ... — many users)
- night_attempts: logins between midnight and 5am
  (normal users in this lab rarely log in then)

One row per IP. That table is what the detector trains on.
"""

import pandas as pd


def build_ip_features(events):
    """Group events by IP and return a DataFrame, one row per IP."""
    if not events:
        return pd.DataFrame(
            columns=["ip", "total_attempts", "failed_count", "failure_rate",
                     "distinct_users", "night_attempts"]
        )

    df = pd.DataFrame(events)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["hour"] = df["timestamp"].dt.hour
    df["is_night"] = df["hour"].between(0, 5).astype(int)
    df["is_failed"] = (~df["success"]).astype(int)

    grouped = df.groupby("ip").agg(
        total_attempts=("success", "size"),
        failed_count=("is_failed", "sum"),
        distinct_users=("user", "nunique"),
        night_attempts=("is_night", "sum"),
    ).reset_index()

    grouped["failure_rate"] = grouped["failed_count"] / grouped["total_attempts"]
    return grouped


FEATURE_COLUMNS = [
    "total_attempts", "failed_count", "failure_rate",
    "distinct_users", "night_attempts",
]
