"""Generate docs/architecture.png and docs/screenshots/*.png with matplotlib.
Run after the sample data exists:
    python scripts/make_diagrams.py
Uses only the real sample data — no invented numbers.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.database import load_events  # noqa: E402
from src.detector import ml_anomaly_scores  # noqa: E402
from src.log_parser import parse_file  # noqa: E402


def architecture_diagram(path):
    fig, ax = plt.subplots(figsize=(12, 3.5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3.5)
    ax.axis("off")
    boxes = [
        (0.2, 1.2, 1.7, 1.1, "Synthetic\nauth.log"),
        (2.2, 1.2, 1.7, 1.1, "Log Parser\n+ SQLite"),
        (4.2, 1.2, 1.7, 1.1, "Features\nper IP"),
        (6.2, 2.0, 1.7, 1.1, "Rules\nBrute force"),
        (6.2, 0.4, 1.7, 1.1, "IsolationForest\nML score"),
        (8.2, 1.2, 1.7, 1.1, "Alerts\nCritical-High-\nMedium-Low"),
        (10.2, 1.2, 1.6, 1.1, "Streamlit\nDashboard"),
    ]
    for x, y, w, h, text in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05",
                                    facecolor="#dbeafe", edgecolor="#1e40af"))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9)
    for x1, y1, x2, y2 in [(1.9, 1.75, 2.2, 1.75), (3.9, 1.75, 4.2, 1.75),
                           (5.9, 1.75, 6.2, 2.4), (5.9, 1.75, 6.2, 0.9),
                           (7.9, 2.55, 8.2, 2.0), (7.9, 0.95, 8.2, 1.5),
                           (9.9, 1.75, 10.2, 1.75)]:
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->", color="#1e40af"))
    ax.set_title("AI-Powered Threat Detection — Architecture", fontsize=13, weight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"Wrote {path}")


def screenshots():
    events, skipped = parse_file("data/sample_auth.log")
    print(f"Parsed {len(events)} events for charts")
    scores = ml_anomaly_scores(events)

    # Failed logins by hour
    import pandas as pd
    df = pd.DataFrame(events)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["hour"] = df["timestamp"].dt.hour
    by_hour = df[df["success"] == False].groupby("hour").size().reindex(range(24), fill_value=0)  # noqa: E712
    fig, ax = plt.subplots(figsize=(9, 4))
    by_hour.plot(kind="bar", ax=ax, color="#dc2626")
    ax.set_title("Failed logins by hour (synthetic data)")
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Failed logins")
    fig.tight_layout()
    fig.savefig("docs/screenshots/failed-logins-by-hour.png", dpi=150)
    plt.close(fig)
    print("Wrote docs/screenshots/failed-logins-by-hour.png")

    # Anomaly scores
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(scores["ip"], scores["anomaly_score"], color="#1e40af")
    ax.set_title("IsolationForest anomaly score by IP (higher = more suspicious)")
    ax.set_xlabel("IP address")
    ax.set_ylabel("Anomaly score")
    plt.xticks(rotation=20)
    fig.tight_layout()
    fig.savefig("docs/screenshots/anomaly-scores.png", dpi=150)
    plt.close(fig)
    print("Wrote docs/screenshots/anomaly-scores.png")


if __name__ == "__main__":
    os.makedirs("docs/screenshots", exist_ok=True)
    architecture_diagram("docs/architecture.png")
    screenshots()
