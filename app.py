"""
app.py — Streamlit security dashboard.

Run it with:
    streamlit run app.py

It reads from data/security.db (created by scripts/run_detection.py).
If the database is empty, it tells you to run the detection script
first — it never invents numbers.
"""
import os
import sys

import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))

from src.database import load_alerts, load_events  # noqa: E402

st.set_page_config(page_title="AI Threat Detection", layout="wide")
st.title("🛡️ AI-Powered Threat Detection and Security Monitoring")
st.write("Synthetic lab data only — no real logs, no real users. See README.md.")

events = load_events()
alerts = load_alerts()

if events.empty:
    st.warning("No events found. Run this first, then refresh:")
    st.code("python scripts/generate_sample_data.py\npython scripts/run_detection.py")
    st.stop()

# --- KPIs ---
total = len(events)
failed = int((events["success"] == 0).sum())
success_rate = 100 * (1 - failed / total) if total else 0
critical = int((alerts["severity"] == "Critical").sum()) if not alerts.empty else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total logins", total)
col2.metric("Failed logins", failed)
col3.metric("Success rate", f"{success_rate:.1f}%")
col4.metric("Critical alerts", critical)

# --- Alerts ---
st.subheader("Alerts by severity")
if alerts.empty:
    st.success("No alerts — nothing suspicious in this data.")
else:
    severity = st.selectbox("Filter by severity", ["All", "Critical", "High", "Medium", "Low"])
    shown = alerts if severity == "All" else alerts[alerts["severity"] == severity]
    st.dataframe(shown[["severity", "ip", "message", "rule"]], use_container_width=True)
    st.write("Alerts by severity:", alerts["severity"].value_counts().to_dict())

# --- Suspicious IPs ---
st.subheader("Suspicious IP addresses")
failed_by_ip = events[events["success"] == 0].groupby("ip").size().sort_values(ascending=False)
st.bar_chart(failed_by_ip)
st.dataframe(failed_by_ip.rename("failed_logins").reset_index(), use_container_width=True)

# --- Failed logins by hour ---
st.subheader("Failed logins by hour")
events["timestamp"] = pd.to_datetime(events["timestamp"])
events["hour"] = events["timestamp"].dt.hour
by_hour = events[events["success"] == 0].groupby("hour").size()
# Show all 24 hours, filling missing hours with 0.
by_hour = by_hour.reindex(range(24), fill_value=0)
st.bar_chart(by_hour)

# --- Timeline ---
st.subheader("Login timeline (success vs failure)")
timeline = events.groupby([events["timestamp"].dt.floor("h"), "success"]).size().unstack(fill_value=0)
timeline.columns = ["Failed" if c == 0 else "Successful" for c in timeline.columns]
st.line_chart(timeline)

# --- Incident history ---
st.subheader("Incident history")
if alerts.empty:
    st.write("No incidents recorded yet.")
else:
    st.dataframe(alerts, use_container_width=True)

st.caption("Data: data/sample_auth.log (synthetic). Model: IsolationForest + rules. See docs/TECHNICAL.md.")
