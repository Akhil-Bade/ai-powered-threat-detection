# Development log

What was built, in what order, and what went wrong. Dates are the build day — no fake history.

## Build order

1. **Project skeleton** — folders `src/`, `scripts/`, `tests/`, `docs/`, `data/`, plus `requirements.txt`, `.gitignore`, `LICENSE`.
2. **Synthetic log generator** (`src/generator.py`) — 400 normal logins, 25 brute-force failures, 6 odd-hour logins, 3 normal failures. Seed 42 so output is repeatable.
3. **Log parser + SQLite storage** (`src/log_parser.py`, `src/database.py`) — regex parsing, two tables, `events` and `alerts`.
4. **Features** (`src/features.py`) — per-IP totals, failure rate, distinct users, night attempts.
5. **Detector** (`src/detector.py`) — rules first, then IsolationForest. Decided to keep both, because rules are explainable and ML can catch unusual behaviour.
6. **Alerts** (`src/alerts.py`) — severity order Critical > High > Medium > Low.
7. **Streamlit dashboard** (`app.py`) — KPIs, alerts table, suspicious IPs, failed-by-hour chart, timeline, incident history. Loads from the DB, never hard-coded.
8. **CLI runner** (`scripts/run_detection.py`) — parse → save → detect → print summary.
9. **Tests** (`tests/test_*.py`) — parser, detector, alerts, database. 12 tests total.
10. **Docs** — README, architecture, installation, technical, test cases, limitations, future work, ownership, interview prep.
11. **Diagrams and charts** — `docs/architecture.png` and `docs/screenshots/` generated with matplotlib from the real sample data.

## Decisions

- **SQLite over Postgres:** no server to install, one file, easy to demo.
- **IsolationForest over a supervised classifier:** we have no labelled "bad IP" training data, so unsupervised fits. It is also easy to explain.
- **Synthetic data only:** safe to put on GitHub, safe to demo. Real logs would contain real users and IPs.
- **Streamlit over Flask:** faster to build a dashboard, less boilerplate for a beginner.

## What was tried, what failed, what was fixed

- **Duplicate alert (found and fixed, Dec 7, 2026):** the first detection run created 3 alerts — the brute-force IP got both a Critical *and* a Low alert for the same behaviour. Cause: the Low branch in `rule_based_alerts()` fired even when High/Critical already existed. Fix: Low now only fires when `2 <= worst < 5`. After the fix: 2 alerts (Critical 1, Medium 1), and all 12 pytest tests still pass.
- **ML ranking surprise (not a bug, documented):** on the full sample data the odd-hour IP scores higher than the brute-force IP in IsolationForest. Rules still catch the brute force correctly. Documented in `docs/TEST_RESULTS.md` and `docs/LIMITATIONS.md`.
- **No Streamlit screenshot:** the headless VM has no browser screenshot tool for the live dashboard, so no dashboard screenshot was faked. The charts in `docs/screenshots/` are real matplotlib charts from the real sample data. See `docs/TEST_RESULTS.md` §7.
- Known at build time: with only 6 IPs, IsolationForest has very little data to learn from. That is documented in `docs/LIMITATIONS.md`, not hidden.
