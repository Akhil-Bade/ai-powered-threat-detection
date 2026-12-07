# Known limitations

Be honest about these in an interview — recruiters trust that more than overclaiming.

1. **Synthetic data only.** The detector was tested on 434 made-up log lines with 6 IPs. It has not been tested on real logs, and real logs are messier (different formats, timezones, missing fields).
2. **Tiny ML training set.** IsolationForest on 6 IPs is a demo. In production you need hundreds or thousands of IPs, more features, and labelled data to measure precision/recall.
3. **No real-time detection.** You must re-run `run_detection.py` to refresh. There is no live log tailing or streaming.
4. **Simple rules can be bypassed.** An attacker who fails 4 times, waits 11 minutes, then fails 4 more times would stay under the 5-in-10-minutes rule.
5. **No authentication on the dashboard.** Anyone who can reach localhost:8501 can see it. Do not expose it on a public network.
6. **No IP reputation / threat intelligence.** "Unusual" only means "not in a hard-coded list of 4 office IPs".
7. **False positives are possible.** A legitimate user travelling, or a script with a wrong password, could trigger a Medium/Low alert.
8. **No alert deduplication beyond one alert per IP per rule.** Re-running detection after clearing the DB is clean; re-running without clearing would duplicate alerts (the script clears the tables first — see `database.py`).
