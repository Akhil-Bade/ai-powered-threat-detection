# LinkedIn portfolio — AI-Powered Threat Detection and Security Monitoring System

> **Honesty note for every item below:** this is a simulated laboratory
> project using synthetic data only. It was not used in production and did
> not detect a real incident. No accuracy, detection-rate, or business-impact
> number appears anywhere in this file, because none was measured.

- **Repository:** https://github.com/Akhil-DSec/ai-powered-threat-detection
- **Built:** December 2026
- **Stack:** Python, scikit-learn, pandas, Streamlit, SQLite

## Professional project description (long version — for a portfolio / About section)

I built a small SIEM-style threat-detection system in Python to learn the
workflow a SOC analyst actually uses: collect logs, parse them, store them,
detect suspicious behaviour, and triage alerts by severity.

It parses Linux `sshd` authentication logs with a regex, stores events in
SQLite, and detects suspicious logins two ways: explainable rules (5+ failed
logins in 10 minutes = High, 10+ = Critical, odd-hour logins from an unknown
IP = Medium) and an unsupervised IsolationForest anomaly detector over five
per-IP features. A Streamlit dashboard reads the database and shows KPIs,
alerts by severity, suspicious IPs, failed logins by hour, a timeline, and
incident history.

All data is synthetic and seeded, so the demo is safe and repeatable: 434
log lines — 400 normal logins, a 25-failure brute-force attack, 6 odd-hour
logins, and 3 mistyped-password failures. On that lab data the system raised
2 alerts (1 Critical, 1 Medium), and 12 pytest tests pass. I also documented
what did not work perfectly: a duplicate-alert bug I found and fixed, and an
ML ranking result on the full 6-IP sample that did not match the rules — both
are in the repo, because a portfolio project is trusted when it is honest
about its limits.

## Suggested LinkedIn project entry

Copy these fields into LinkedIn → Add project:

- **Project name:** AI-Powered Threat Detection and Security Monitoring System
- **Associated with:** Self-directed portfolio project (not an employer)
- **Start date:** December 2026 — **End date:** December 2026
  (update the end date only if you make further commits)
- **Project URL:** https://github.com/Akhil-DSec/ai-powered-threat-detection
- **Description:**

> Built a SIEM-style threat-detection system in Python using synthetic
> Linux auth logs only. Parses sshd logs with regex, stores events in
> SQLite, detects brute-force and odd-hour logins with rule-based alerts
> and a scikit-learn IsolationForest anomaly detector, and presents
> severity-ranked alerts (Critical / High / Medium / Low) in a Streamlit
> dashboard. Lab result on a seeded 434-line sample: 2 alerts (1 Critical,
> 1 Medium), 12 pytest tests passing. Documented limitations honestly,
> including a duplicate-alert bug found and fixed during testing.

- **Skills to attach:** Python, scikit-learn, pandas, Streamlit, SQLite,
  SIEM, Log Analysis, Anomaly Detection, Incident Response, pytest
  (attach only skills you can demonstrate from the code — all of these are
  in the repo)

## GitHub repository description

Use this as the repo's "About" description (it is the description already
in use — keep it, do not replace it with a longer one):

> AI-Powered Threat Detection and Security Monitoring System — Python,
> scikit-learn, Streamlit, SQLite, synthetic logs only

GitHub topics to add (optional, all defensible from the code):
`python`, `cybersecurity`, `siem`, `threat-detection`, `isolation-forest`,
`streamlit`, `sqlite`, `log-analysis`, `soc`, `pytest`

## Technical skills demonstrated

Each skill below maps to a file or test a recruiter can open:

| Skill | Evidence in the repo |
|---|---|
| Python | All source files; `src/`, `app.py`, `scripts/` |
| Log parsing / regex | `src/log_parser.py` — one regex extracts timestamp, user, IP, success/failure; malformed lines are skipped and counted, not crashed on |
| SIEM concepts | Full pipeline in `docs/ARCHITECTURE.md`: collect → parse → store → detect → triage → incident history |
| Anomaly detection (unsupervised ML) | `src/detector.py` — IsolationForest, `contamination=0.1`, `random_state=42`; features in `src/features.py` |
| Rule-based detection | `src/detector.py` — `rule_based_alerts()`: brute-force 5/10-in-10-minutes, odd-hour, unusual IP |
| SQL / SQLite | `src/database.py` — `events` and `alerts` tables, parameterised inserts, save/load round-trips tested |
| Data analysis with pandas | `src/features.py` (groupby per IP), `app.py` (KPIs, charts) |
| Dashboard / data visualisation | `app.py` (Streamlit), `docs/screenshots/` (matplotlib charts from real sample data) |
| Testing | `tests/` — 12 pytest tests, 12 passed |
| Incident triage | `src/alerts.py` — severity ordering Critical > High > Medium > Low |
| Technical documentation | `docs/` — architecture, technical, test cases/results, limitations, future work, interview prep |
| Git / GitHub | Repo commit history; see `docs/OWNERSHIP.md` for the personal-commit checklist |

## Suggested professional announcement post

Post this once, when the repo is clean and the README renders correctly.
Do not post a dashboard screenshot you do not have — the repo has real
matplotlib charts, but no live dashboard screenshot yet (take one first if
you want to include it).

> I built a small SIEM-style threat-detection system in Python to learn
> how SOC monitoring actually works — and to have something real to show
> for it, not just a certificate.
>
> It parses Linux auth logs, stores them in SQLite, and flags suspicious
> logins two ways: rules I can explain (5+ failed logins in 10 minutes,
> odd-hour logins from an unknown IP) and an IsolationForest anomaly
> detector for behaviour I did not write a rule for. Alerts are ranked
> Critical to Low in a Streamlit dashboard.
>
> Everything runs on synthetic data I generated myself, so it is safe to
> demo. On the lab sample (434 log lines) it raised 2 alerts — 1 Critical
> for a simulated brute-force attack, 1 Medium for an odd-hour login —
> and 12 pytest tests pass.
>
> I also wrote up what did not work perfectly: a duplicate-alert bug I
> found and fixed, and an ML ranking result that did not match the rules
> on a tiny 6-IP sample. I would rather show honest limits than claim a
> perfect model.
>
> Repo: https://github.com/Akhil-DSec/ai-powered-threat-detection
>
> I am transitioning into cybersecurity and looking for SOC / security
> analyst roles. Feedback from people in the field is very welcome.
>
> #CyberSecurity #Python #SIEM #SOC #MachineLearning #PortfolioProject

### Shorter version (if you prefer a one-paragraph post)

> Built a Python threat-detection lab: it parses synthetic Linux auth
> logs, stores them in SQLite, detects brute-force and odd-hour logins
> with rules + an IsolationForest model, and shows severity-ranked
> alerts in a Streamlit dashboard. 434-line lab sample → 2 alerts
> (1 Critical, 1 Medium), 12 pytest tests passing. Full write-up,
> including what did not work, is in the repo:
> https://github.com/Akhil-DSec/ai-powered-threat-detection
> #CyberSecurity #Python #SIEM

## Before you post or add this to LinkedIn

- [ ] Repo root is clean (only project files — no zip or helper script
      left over from uploading).
- [ ] README renders — open the repo link in a browser and read it once.
- [ ] You can run the demo live: `python scripts/generate_sample_data.py`,
      `python scripts/run_detection.py`, `streamlit run app.py`.
- [ ] You can explain every file in 30 seconds — cheat sheet in
      `docs/INTERVIEW_PREP.md`.
- [ ] You have read `docs/LIMITATIONS.md` and can state the limits out
      loud without prompting.
- [ ] Optional, high value: take a real dashboard screenshot on your own
      machine and add it to `docs/screenshots/` — do not post a screenshot
      you did not take yourself.
