# Architecture

![Architecture diagram](architecture.png)

## Components

| Component | File | What it does |
|---|---|---|
| Synthetic log generator | `src/generator.py` | Creates fake `auth.log` lines: normal logins, brute force, odd-hour logins |
| Log parser | `src/log_parser.py` | Regex-parses each line into timestamp, user, IP, success/failure |
| Database | `src/database.py` | SQLite tables `events` and `alerts` in `data/security.db` |
| Feature engineering | `src/features.py` | Per-IP: total, failed, failure rate, distinct users, night attempts |
| Detector — rules | `src/detector.py` | 5+ fails in 10 min = High, 10+ = Critical, odd-hour + unusual IP = Medium |
| Detector — ML | `src/detector.py` | IsolationForest, contamination 0.1, random_state 42, anomaly score per IP |
| Alerts | `src/alerts.py` | Severity ordering Critical > High > Medium > Low |
| Dashboard | `app.py` | Streamlit: KPIs, alerts, suspicious IPs, charts, incident history |
| CLI runner | `scripts/run_detection.py` | Parse → save → detect → save alerts → print summary |

## Data flow

```mermaid
flowchart LR
    A[Synthetic auth.log] --> B[Log Parser]
    B --> C[SQLite events]
    C --> D[Features per IP]
    D --> E[Rules]
    D --> F[IsolationForest]
    E --> G[Alerts]
    F --> G
    G --> H[Streamlit Dashboard]
    C --> H
```

## Technologies

- Python 3.12 — all logic
- pandas — tables and grouping
- scikit-learn — IsolationForest
- Streamlit — dashboard
- SQLite — storage, no server needed
- matplotlib — charts and the architecture diagram
- pytest — tests

## Why this design?

- **SQLite, not a server DB:** a beginner can run it anywhere, and the whole state is one file.
- **Rules + ML together:** rules are explainable and fast; ML can catch unusual behaviour with no rule.
- **Synthetic data:** safe to share on GitHub, safe to demo in an interview.
- **Small functions:** each file does one job, so a beginner can explain it in 30 seconds (see `docs/INTERVIEW_PREP.md`).
