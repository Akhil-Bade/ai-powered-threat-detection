# AI-Powered Threat Detection and Security Monitoring System

A hands-on, SIEM-style security project built with Python, scikit-learn, pandas, Streamlit and SQLite — using **only synthetic log data**.

It parses Linux-style authentication logs, stores them in SQLite, detects brute-force and odd-hour logins with rules **and** an IsolationForest anomaly detector, and shows the results in a web dashboard with alerts by severity.

## Why I built this

I am transitioning into cybersecurity. During my December 2026 job search I kept seeing the same tools in postings — Splunk, Microsoft Sentinel, CrowdStrike, Python, SIEM, SOC monitoring — and I wanted hands-on practice, not just theory.

So I built a small SIEM-like system myself: log parsing, a database, a machine-learning detector, alerts, and a dashboard. I used AI as a tutor / pair-programmer to help me write and debug the code, and I ran it, tested it, and can walk through every file live. I am still a beginner, and this project is how I am learning the workflow a SOC analyst actually uses: collect logs → look for patterns → investigate alerts → document what happened.

I do not claim any prior security job, degree, or experience I do not have. This project is the evidence of what I *can* do now.

## What it does

- Parses synthetic `auth.log` lines (success / failure, user, IP, time)
- Counts failed logins per user and per IP
- Detects repeated failed logins, odd-hour logins, and unusual IPs
- Scores each IP with IsolationForest (unsupervised anomaly detection)
- Creates alerts: **Critical, High, Medium, Low**
- Shows a Streamlit dashboard: KPIs, alerts, suspicious IPs, failed logins by hour, timeline, incident history
- Keeps an incident history in SQLite

## Architecture

```
Synthetic auth.log
      |
      v
  Log Parser (src/log_parser.py)
      |
      v
  SQLite (data/security.db) — events + alerts
      |
      v
  Features (src/features.py) — per-IP counts, failure rate, night logins
      |
      +--> Rules (src/detector.py) — brute force, odd hour, unusual IP
      +--> ML (IsolationForest) — anomaly score per IP
      |
      v
  Alerts (src/alerts.py) — Critical / High / Medium / Low
      |
      v
  Streamlit Dashboard (app.py)
```

See `docs/ARCHITECTURE.md` and `docs/architecture.png` for the full diagram.

## Quick start

```bash
git clone <your-repo-url>
cd ai-powered-threat-detection

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/generate_sample_data.py
python scripts/run_detection.py
# Parsed 434 events, created 2 alerts: Critical 1, Medium 1
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

Full steps: see `docs/INSTALLATION.md`.

## Run the tests

```bash
python -m pytest -v
```

Tests use only safe, simulated events. See `docs/TEST_CASES.md` and `docs/TEST_RESULTS.md` for what passed, what failed, and known false positives.

## Project layout

```
app.py                          Streamlit dashboard
src/log_parser.py               Parse auth.log lines
src/generator.py                Make synthetic log data
src/features.py                 Per-IP numbers for the model
src/detector.py                 Rules + IsolationForest
src/database.py                 SQLite storage
src/alerts.py                   Severity ordering
scripts/generate_sample_data.py Generate data/sample_auth.log
scripts/run_detection.py        Parse -> detect -> save alerts (CLI)
tests/                          pytest tests
docs/                           Architecture, install, technical, tests,
                                limitations, future work, interview prep
data/sample_auth.log            Synthetic log (~434 lines)
```

## Push to GitHub

This repo is ready to push. Create an **empty** repo on GitHub first (do not add a README there), then:

```bash
git remote add origin https://github.com/<your-username>/ai-powered-threat-detection.git
git branch -M main
git push -u origin main
```

Change the git user name/email to your own GitHub email first if needed:
```bash
git config user.name "Your Name"
git config user.email "you@example.com"
```

See `docs/OWNERSHIP.md` for how to make this project yours and prove it.

## Known limitations

- Synthetic data only — it does not prove the detector works on real logs.
- IsolationForest is unsupervised and can flag normal-but-rare behaviour.
- No real-time log tailing; run `run_detection.py` again to refresh.
- No authentication on the dashboard — do not expose it publicly.

Full list: `docs/LIMITATIONS.md`. Future ideas: `docs/FUTURE.md`.

## Safety

All data is synthetic. No real logs, credentials, or systems were used or attacked. Do not point this at a real production log without permission and a proper review.
