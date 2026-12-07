# Test results — verified run, Dec 7, 2026 (VM, Python 3.12.3)

All output below is copied from the actual runs in this VM. Nothing is fabricated.

## Environment

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
# ok 1.40.1 1.5.2 2.2.3   (streamlit, scikit-learn, pandas)
```

## 1. Generate sample data

```
$ .venv/bin/python scripts/generate_sample_data.py
Wrote 434 synthetic log lines to data/sample_auth.log
```

## 2. Run detection (first run — before the duplicate-alert fix)

```
$ .venv/bin/python scripts/run_detection.py
Parsed 434 events, skipped 0 lines
Saved 434 events to data/security.db
Created 3 alerts: {'Critical': 1, 'High': 0, 'Medium': 1, 'Low': 1}
  [Medium] 198.51.100.23 — Odd-hour login (6 attempts, 00:00-05:00) from unusual IP 198.51.100.23
  [Critical] 203.0.113.45 — 25 failed logins in 10 minutes from 203.0.113.45 — possible brute-force attack
  [Low] 203.0.113.45 — Unusual IP 203.0.113.45 with 25 failed logins
```

**Failure found:** the brute-force IP got *two* alerts — Critical *and* Low — for the same behaviour. That was a bug in `rule_based_alerts()`: the Low branch fired even when a High/Critical alert already existed for that IP.

**Fix:** changed the Low branch to only fire when `2 <= worst < 5` (see `src/detector.py`). Re-ran detection.

## 3. Run detection (after the fix — final result)

```
Parsed 434 events, skipped 0 lines
Saved 434 events to data/security.db
Created 2 alerts: {'Critical': 1, 'High': 0, 'Medium': 1, 'Low': 0}
  [Medium] 198.51.100.23 — Odd-hour login (6 attempts, 00:00-05:00) from unusual IP 198.51.100.23
  [Critical] 203.0.113.45 — 25 failed logins in 10 minutes from 203.0.113.45 — possible brute-force attack

Top anomaly scores (IsolationForest, higher = more suspicious):
           ip  anomaly_score
198.51.100.23       0.017284
 203.0.113.45      -0.017284
 192.168.1.10      -0.171958
 192.168.1.11      -0.186194
 192.168.1.12      -0.236429
     10.0.0.5      -0.249921
```

**Honest note on the ML result:** on the full sample data, the odd-hour IP (198.51.100.23) scores *higher* than the brute-force IP (203.0.113.45). The rules still catch the brute force correctly (Critical), but the ML ranking is not perfect — with only 6 IPs, the model has very little to learn from. In the isolated unit test (`test_ml_scores_return_a_table`, 4 IPs built for that test) the brute-force IP *does* rank first. Both facts are true; the difference shows why the ML part is a demo, not production. See `docs/LIMITATIONS.md`.

## 4. pytest

```
$ .venv/bin/python -m pytest -v
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-8.3.4
collected 12 items

tests/test_alerts.py::test_sort_alerts_worst_first PASSED
tests/test_alerts.py::test_count_by_severity PASSED
tests/test_database.py::test_save_and_load_events PASSED
tests/test_database.py::test_save_and_load_alerts PASSED
tests/test_detector.py::test_brute_force_triggers_critical PASSED
tests/test_detector.py::test_normal_login_does_not_alert PASSED
tests/test_detector.py::test_odd_hour_unusual_ip_triggers_medium PASSED
tests/test_detector.py::test_ml_scores_return_a_table PASSED
tests/test_parser.py::test_parse_accepted_line PASSED
tests/test_parser.py::test_parse_failed_line PASSED
tests/test_parser.py::test_parse_bad_line_returns_none PASSED
tests/test_parser.py::test_count_failed_by_ip PASSED

============================== 12 passed in 2.05s ==============================
```

Re-run after the duplicate-alert fix: **12 passed in 2.01s** (same 12 tests).

## 5. Streamlit smoke test

```
$ .venv/bin/streamlit run app.py --server.port 8501 --server.headless true
# (background, sleep 12s)
$ curl -s -o /dev/null -w "HTTP:%{http_code}" http://localhost:8501/
HTTP:200
# First bytes of the response were a normal Streamlit HTML page.
# Server was then killed.
```

**Result: HTTP 200 — dashboard loads.**

## 6. Diagrams and charts

```
$ .venv/bin/python scripts/make_diagrams.py
Wrote docs/architecture.png
Parsed 434 events for charts
Wrote docs/screenshots/failed-logins-by-hour.png
Wrote docs/screenshots/anomaly-scores.png
```

Files verified by reading them back as images: architecture diagram, failed-logins-by-hour (spike at 14:00 = brute force, small bar at 03:00 = odd-hour), and anomaly-scores chart all render correctly.

## 7. What was NOT verified

- **No real Streamlit screenshot** was captured in this headless VM — there is no browser screenshot tool here that can render the live dashboard. The charts in `docs/screenshots/` are real matplotlib charts from the real sample data, not dashboard screenshots. Do **not** claim a dashboard screenshot exists. To take one yourself: run `streamlit run app.py`, open http://localhost:8501, and screenshot your browser.
- **No GitHub push was tested** — no remote was created and no credentials were available. The push commands in the README are standard git commands, untested against a real remote in this VM.
