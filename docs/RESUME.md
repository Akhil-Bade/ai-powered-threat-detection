# Resume — AI-Powered Threat Detection and Security Monitoring System

> **Scope label — read this first.**
> This is a **simulated laboratory project, built with synthetic data only**.
> It is not a production system, it was not deployed against real users or real
> logs, and it did not detect a real security incident. Every number below comes
> from the verified lab run documented in `docs/TEST_RESULTS.md` (Dec 7, 2026).
> No detection accuracy, precision/recall, percentage improvement, or business
> impact is claimed, because none was measured.

- **Project:** AI-Powered Threat Detection and Security Monitoring System
- **Repository:** https://github.com/Akhil-DSec/ai-powered-threat-detection
- **Stack:** Python 3.12.3, scikit-learn 1.5.2, pandas 2.2.3, Streamlit 1.40.1,
  SQLite, matplotlib 3.9.2, pytest 8.3.4
- **Status:** Working lab system — code, tests, docs, and charts verified Dec 7, 2026

## Professional summary

Built a small SIEM-style threat-detection system in Python that parses Linux
`sshd` authentication logs, stores events in SQLite, and detects suspicious
logins with two complementary methods — explainable rules and an unsupervised
IsolationForest anomaly detector — presenting the results as severity-ranked
alerts in a Streamlit dashboard. The system was developed and validated only
on a seeded synthetic log of 434 lines (400 normal logins, 25 brute-force
failures, 6 odd-hour logins, 3 normal failures), so every result below is a
laboratory result, not a production result. The work covers the full SOC
workflow in miniature: collect → parse → store → detect → triage → document,
with 12 passing pytest tests and a documented failure found and fixed during
testing.

## Resume bullets (use 5–7, each defensible from code or tests)

1. **Built a log-to-alert pipeline in Python** that parses Linux `sshd` auth
   lines with a regex (`src/log_parser.py`), extracts timestamp, user, IP, and
   success/failure, and stores the parsed events in SQLite
   (`src/database.py`, tables `events` and `alerts`); the verified lab run
   parsed **434 events and skipped 0 lines** (`docs/TEST_RESULTS.md` §3).
2. **Implemented rule-based detection** (`src/detector.py`, `rule_based_alerts`)
   for brute force — 5+ failed logins from one IP in 10 minutes = High,
   10+ = Critical — and odd-hour logins (00:00–05:00) from an IP outside a
   4-address known-office list = Medium; on the synthetic sample this raised
   **1 Critical alert** (203.0.113.45, 25 failed logins in 10 minutes) and
   **1 Medium alert** (198.51.100.23, odd-hour login).
3. **Added unsupervised anomaly detection with scikit-learn IsolationForest**
   (`contamination=0.1`, `random_state=42`) over five per-IP features —
   total attempts, failed count, failure rate, distinct users, night attempts
   (`src/features.py`) — returning a ranked anomaly-score table; on the full
   6-IP sample the odd-hour IP scored highest (0.017284), ahead of the
   brute-force IP (−0.017284), a ranking surprise that is documented, not
   hidden (see "Limitations" below).
4. **Built a Streamlit SOC-style dashboard** (`app.py`) that reads only from
   SQLite — never hard-coded numbers — and shows KPIs (434 total logins,
   53 failed logins in the verified sample run), alerts by severity with a
   filter, suspicious IPs, failed logins by hour, a login timeline, and
   incident history; a smoke test returned **HTTP 200** on localhost:8501.
5. **Wrote 12 pytest tests** (`tests/test_parser.py`, `test_detector.py`,
   `test_alerts.py`, `test_database.py`) covering parser behaviour including
   malformed lines, brute-force → Critical, normal logins → no Critical/High
   alert, odd-hour → Medium, ML score-table shape, alert severity ordering,
   and SQLite save/load round-trips; **12 passed** (re-run Dec 7, 2026).
6. **Found and fixed a real defect during testing:** the first detection run
   created 3 alerts because the brute-force IP received both a Critical and
   a Low alert for the same behaviour; traced it to the Low branch in
   `rule_based_alerts()`, fixed it so Low only fires when `2 <= worst < 5`,
   and re-ran detection — **2 alerts (Critical 1, Medium 1)** — with all
   12 tests still passing.
7. **Generated the test data safely and reproducibly** (`src/generator.py`,
   seed 42): 400 normal daytime logins, a 25-failure brute-force attack
   against `root`/`admin` from 203.0.113.45, 6 odd-hour logins from
   198.51.100.23, and 3 mistyped-password failures from a normal user — all
   using documentation-range IPs and invented users, with no real logs,
   credentials, or systems.

## Technologies and tools

| Area | Technology | Where / version |
|---|---|---|
| Language | Python 3.12.3 | All logic |
| Machine learning | scikit-learn 1.5.2 — IsolationForest | `src/detector.py` |
| Data handling | pandas 2.2.3 | `src/features.py`, `app.py` |
| Dashboard | Streamlit 1.40.1 | `app.py` |
| Storage | SQLite (stdlib `sqlite3`), file `data/security.db` | `src/database.py` |
| Charts / diagrams | matplotlib 3.9.2 | `scripts/make_diagrams.py` |
| Testing | pytest 8.3.4 | `tests/` |
| Version control | Git / GitHub | Repo above; see `docs/OWNERSHIP.md` |
| Log format | Linux `sshd` auth log (synthetic) | `data/sample_auth.log` |

## Security concepts demonstrated

- **SIEM workflow:** collect → parse → normalise → store → detect → triage
  by severity → retain incident history.
- **Brute-force / credential access:** many failed logins in a short window
  from one IP, targeting `root`/`admin` — MITRE ATT&CK Credential Access,
  technique T1110 (Brute Force), in its basic form.
- **Anomaly detection:** unsupervised learning for behaviour with no rule —
  and its limits when the training set is tiny (6 IPs).
- **Severity triage:** Critical / High / Medium / Low, worst-first ordering
  (`src/alerts.py`), so an analyst checks the most urgent alert first.
- **False positives vs false negatives:** the 5-failure threshold avoids
  alerting on a normal user mistyping a password 3 times (verified in the
  sample run — bob's 3 failures raised no High/Critical alert), while a slow
  attacker failing 4 times, waiting 11 minutes, and failing 4 more times
  would stay under the rule — a documented gap, not a hidden one.
- **Known vs unknown hosts:** "unusual IP" in this lab means only "not in
  the hard-coded 4-address office list" — no threat-intelligence lookup was
  used, and none is claimed.
- **Safe lab practice:** synthetic data only, documentation-range IPs
  (192.168.x.x, 10.0.0.x, 203.0.113.x, 198.51.100.x), invented users,
  seeded/reproducible data, no real systems attacked or monitored.

## Architecture and implementation

```
Synthetic auth.log (434 lines, seed 42)
      |
      v
Log Parser — src/log_parser.py (regex; bad lines skipped and counted)
      |
      v
SQLite — src/database.py (events + alerts; save clears tables first,
         so re-running detection does not duplicate rows)
      |
      v
Features — src/features.py (per-IP: total, failed, failure rate,
          distinct users, night attempts; pandas groupby)
      |
      +--> Rules — src/detector.py (brute_force_10 / brute_force_5 /
      |      odd_hour_unusual_ip / unusual_ip)
      +--> ML — src/detector.py (IsolationForest, contamination 0.1,
      |      random_state 42; score flipped with -decision_function
      |      so higher = more suspicious)
      |
      v
Alerts — src/alerts.py (severity order Critical > High > Medium > Low)
      |
      v
Dashboard — app.py (Streamlit; reads SQLite; KPIs, alerts table,
          suspicious IPs, failed-by-hour, timeline, incident history)
CLI runner — scripts/run_detection.py (parse → save → detect → save
          alerts → print summary)
```

Full diagram: `docs/architecture.png` and `docs/ARCHITECTURE.md`.

Key implementation choices, and why:

- **Rules + ML together:** rules are fast, explainable, and reliable for
  known attacks; ML can flag unusual behaviour no rule covers. Neither is
  presented as sufficient alone.
- **SQLite, not a server database:** one file, no install, easy to demo;
  explicitly not a production choice.
- **Dashboard reads the database:** if the database is empty, `app.py`
  shows a warning telling the user to run detection first. It never
  invents numbers.
- **Seeded data (seed 42):** the same 434-line log is generated every run,
  so the demo and the tests are repeatable.
- **ML guard:** `ml_anomaly_scores()` returns an empty table instead of
  crashing when fewer than 3 IPs are present.
- **Detection entry point `detect_all()`** also adds a High alert for the
  single most anomalous IP when its score is above 0.05 and no rule already
  covers it — this did not fire on the full sample run, because the top
  scoring IP (198.51.100.23) already had a Medium rule alert.

## Actual testing and validation performed

All results are from the verified run in `docs/TEST_RESULTS.md` (Dec 7, 2026,
VM, Python 3.12.3) and the test files in `tests/`. Nothing below is a
production measurement.

### End-to-end lab run (after the duplicate-alert fix)

| Step | Command | Verified result |
|---|---|---|
| Generate data | `python scripts/generate_sample_data.py` | Wrote 434 synthetic log lines |
| Run detection | `python scripts/run_detection.py` | Parsed 434 events, skipped 0 lines; saved 434 events; created **2 alerts: Critical 1, High 0, Medium 1, Low 0** |
| Critical finding | — | 203.0.113.45 — 25 failed logins in 10 minutes — possible brute-force attack |
| Medium finding | — | 198.51.100.23 — odd-hour login (6 attempts, 00:00–05:00) from unusual IP |
| ML scores (full 6-IP sample) | — | 198.51.100.23: 0.017284; 203.0.113.45: −0.017284; 192.168.1.10: −0.171958; 192.168.1.11: −0.186194; 192.168.1.12: −0.236429; 10.0.0.5: −0.249921 |
| Sample composition (from `data/security.db`) | — | 434 events, 53 failed logins; failed by IP: 203.0.113.45: 25, 192.168.1.11: 12, 192.168.1.12: 6, 10.0.0.5: 5, 198.51.100.23: 4, 192.168.1.10: 1 |

### pytest — 12 tests, 12 passed

| File | Tests | What is checked |
|---|---|---|
| `tests/test_parser.py` (P1–P4) | 4 | Parse Accepted line, parse Failed line, bad line returns None (no crash), count failed by IP |
| `tests/test_detector.py` (D1–D4) | 4 | 12 failures in 10 min → Critical; 3 normal logins → no Critical/High; 1 login at 03:05 from unusual IP → Medium; ML score table returned and, in the isolated 4-IP test case, brute-force IP ranked first |
| `tests/test_alerts.py` (A1–A2) | 2 | Sort Low/Critical/High → Critical, High, Low; count by severity |
| `tests/test_database.py` (DB1–DB2) | 2 | Save 1 event, load it back; save 1 alert, load it back |

Full test list and expected results: `docs/TEST_CASES.md`.

### Dashboard smoke test

Streamlit started headless on port 8501; `curl http://localhost:8501/` returned
**HTTP 200** and the first bytes of a normal Streamlit HTML page. Server was
then stopped. This proves the dashboard loads — it is not a usability or
performance test.

### What was NOT verified — do not claim it

- **No real Streamlit dashboard screenshot exists yet.** The headless VM had
  no browser screenshot tool. The charts in `docs/screenshots/` are real
  matplotlib charts generated from the real sample data
  (`docs/screenshots/failed-logins-by-hour.png` — spike at 14:00 = brute
  force, small bar at 03:00 = odd-hour; `docs/screenshots/anomaly-scores.png`),
  not dashboard screenshots. Take a real one by running
  `streamlit run app.py` and screenshotting the browser.
- **No precision, recall, F1, accuracy, or detection rate was measured.**
  There is no labelled real-world dataset, so none of those numbers exist.
- **No performance, latency, or throughput measurement was made.**
- **No real attack was detected.** Both alerts are from the synthetic
  brute-force and odd-hour scenarios I generated myself.
- **No GitHub push was tested in the original VM run** (noted in
  `docs/TEST_RESULTS.md` §7); the repo was pushed separately afterwards —
  see the repo commit history, not this document, for that.

## Technical challenges and solutions

| Challenge | What happened | Solution / outcome |
|---|---|---|
| Duplicate alert for one IP | First detection run created 3 alerts: the brute-force IP got Critical **and** Low for the same behaviour. | Traced to the Low branch in `rule_based_alerts()` firing even when High/Critical already existed. Fixed: Low only fires when `2 <= worst < 5`. Re-ran: 2 alerts, 12/12 tests still pass. |
| ML ranking did not match the rules | On the full 6-IP sample, IsolationForest ranked the odd-hour IP (0.017284) above the brute-force IP (−0.017284). | Investigated, not hidden: with only 6 IPs the model has very little to learn from. Rules still catch the brute force correctly (Critical). Documented in `docs/TEST_RESULTS.md` and `docs/LIMITATIONS.md`; the isolated 4-IP unit test (D4) does rank the brute-force IP first — both facts are stated, with their different scopes. |
| No labelled attack data | A supervised classifier needs labelled "bad IP" examples, which did not exist. | Chose unsupervised IsolationForest, which learns what normal looks like from the data itself, and paired it with explainable rules. |
| Keeping the dashboard honest | A dashboard that hard-codes numbers can be faked by editing a chart. | `app.py` reads only from SQLite and warns when the database is empty, telling the user to run detection first. |
| Threshold choice | A threshold of 1 failure would alert on every typo; too high a threshold misses real attacks. | 5 failures in 10 minutes = High, 10 = Critical. Verified: bob's 3 mistyped failures raised no High/Critical alert; 25 failures in 10 minutes raised Critical. The slow-attack gap (4 + wait + 4) is documented as a limitation. |
| Small data, big claims | Only 6 IPs in the sample — easy to overclaim ML performance. | Documented the limit in `docs/LIMITATIONS.md` and in every summary here; no accuracy or detection-rate claim is made anywhere in this pack. |

## Evidence checklist (for a recruiter who asks "prove it")

| Evidence | Location |
|---|---|
| Source code | `app.py`, `src/*.py`, `scripts/*.py` |
| Tests | `tests/` — 12 tests, 12 passed |
| Test report | `docs/TEST_RESULTS.md`, `docs/TEST_CASES.md` |
| Architecture diagram | `docs/architecture.png`, `docs/ARCHITECTURE.md` |
| Charts from real sample data | `docs/screenshots/failed-logins-by-hour.png`, `docs/screenshots/anomaly-scores.png` |
| Sample security findings | Detection run output in `docs/TEST_RESULTS.md` §3 (Critical + Medium, above) |
| Sample data | `data/sample_auth.log` (434 synthetic lines) |
| Configuration | `requirements.txt` (pinned versions), `.gitignore`, `LICENSE` (MIT) |
| Technical documentation | `docs/TECHNICAL.md`, `docs/INSTALLATION.md` |
| Limitations / future work | `docs/LIMITATIONS.md`, `docs/FUTURE.md` |
| Interview preparation | `docs/INTERVIEW_PREP.md` (30 Q&A) |
| Live demo | `python scripts/generate_sample_data.py && python scripts/run_detection.py && streamlit run app.py`, then open http://localhost:8501 |
| **Not yet available** | Real dashboard screenshot (take one on your own machine — see `docs/TEST_RESULTS.md` §7) |

## What NOT to say in an interview

- Do not say "the model is 95% accurate" (or any accuracy number) — it was
  never measured.
- Do not say "it detected a real attack" — both alerts are simulated.
- Do not say "it is production-ready" — it has no live log tailing, no
  authentication on the dashboard, no alert deduplication beyond one alert
  per IP per rule, and no threat-intelligence lookup.
- Do not say "the ML ranks brute force first" without the scope: that is
  true in the isolated 4-IP unit test (D4), not on the full 6-IP sample run.
- If asked about a line you cannot explain, say so — "I used AI as a tutor
  and pair-programmer to draft that part, I tested it, and here is what I
  understand it does" — then explain what you do understand. See
  `docs/OWNERSHIP.md`.
