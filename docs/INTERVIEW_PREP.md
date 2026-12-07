# Interview preparation

## Resume bullet (2–3 lines)

> Built an AI-powered threat detection and security monitoring system in Python that parses synthetic Linux authentication logs, stores events in SQLite, detects brute-force and odd-hour logins with rule-based alerts and an IsolationForest anomaly detector, and presents alerts by severity in a Streamlit dashboard. Includes pytest tests, documentation, and a reproducible local setup.

## GitHub description (1–2 sentences)

> AI-powered threat detection and security monitoring system — synthetic auth logs, SQLite, IsolationForest anomaly detection, rule-based alerts, and a Streamlit SOC-style dashboard. Built with Python, scikit-learn, pandas, and Streamlit.

## 2-minute recruiter explanation

> "I am transitioning into cybersecurity, and I wanted hands-on practice, not just theory. So I built a small SIEM-style system in Python. It takes Linux authentication logs, parses them, and stores them in a database. Then it looks for attacks — for example, lots of failed logins from one IP in a few minutes, or a login at 3am from an IP we have never seen. I used simple rules for the attacks I know about, and a machine-learning model called IsolationForest to flag unusual behaviour I did not write a rule for. Everything shows up in a dashboard with alerts ranked Critical, High, Medium, and Low, so a SOC analyst can see what to check first. All the data is synthetic, so it is safe to demo, and I have tests and documentation so I can explain every part."

## 5-minute technical explanation

> "The pipeline is: synthetic log → parser → SQLite → features → detector → alerts → dashboard.
>
> First, I generate a synthetic auth.log — about 434 lines — with normal daytime logins, a brute-force attack of 25 failed logins for root and admin from one IP, and odd-hour logins at 3am from an unusual IP. That lets me test safely.
>
> The parser uses a regex to pull timestamp, user, IP, and Accepted or Failed from each sshd line, and stores it in SQLite — tables for events and alerts.
>
> For the model, I group events by IP and calculate features: total attempts, failed count, failure rate, distinct users tried, and night attempts. A brute-force IP has a failure rate near 1.0 and tries several users, while a normal IP has a failure rate around 0.08.
>
> Detection is two parts. Rules: 5 or more failures in 10 minutes is High, 10 or more is Critical, odd-hour from an unusual IP is Medium. And IsolationForest, an unsupervised model — it learns what normal looks like without labels, by seeing how quickly it can isolate an IP in random trees. Unusual IPs isolate quickly and get a high anomaly score. I use contamination 0.1 and random_state 42 so it is repeatable.
>
> Alerts go back into SQLite, and the Streamlit dashboard reads the database — it does not hard-code numbers — and shows KPIs, an alerts table, suspicious IPs, failed logins by hour, and a timeline.
>
> I tested it with pytest — 12 tests — including a brute-force case that should alert, and a normal login case that should not. The limitations are honest: only six IPs in the sample, so the ML part is a demo, not production, and there is no live tailing yet."

## Explain each file in 30 seconds

| File | Say this |
|---|---|
| `app.py` | "The Streamlit dashboard. It reads the database and shows KPIs, alerts, and charts." |
| `src/log_parser.py` | "Turns one text log line into a row: time, user, IP, success or failure." |
| `src/generator.py` | "Makes safe fake log data — normal logins, a brute-force attack, odd-hour logins." |
| `src/features.py` | "Groups logins by IP and calculates numbers the model can use." |
| `src/detector.py` | "Rules for brute force, plus IsolationForest for unusual IPs." |
| `src/database.py` | "SQLite storage — events and alerts tables." |
| `src/alerts.py` | "Orders alerts Critical, High, Medium, Low." |
| `scripts/run_detection.py` | "Runs the whole pipeline from the command line and prints a summary." |
| `tests/` | "pytest tests — parser, detector, alerts, database." |

## 25 interview questions and answers

**1. What does this project do?**
It parses authentication logs, detects suspicious logins, and shows alerts in a dashboard.

**2. Why did you build it?**
I was transitioning into cybersecurity and wanted hands-on SIEM practice with the tools I saw in job postings — Python, Splunk/Sentinel concepts, SOC monitoring.

**3. What data did you use?**
Only synthetic data I generated myself — fake users, fake IPs from documentation ranges, no real logs or credentials.

**4. How does the log parser work?**
A regex extracts the date, time, Accepted/Failed, username, and IP from each sshd line. Bad lines are skipped and counted, not crashed on.

**5. Why SQLite?**
No server to install, one file, easy to demo and to share. Good for a portfolio project; a production SIEM would use something else.

**6. What features did you give the model?**
Per IP: total attempts, failed count, failure rate, distinct users, and night attempts.

**7. What is IsolationForest, in plain English?**
An unsupervised model that isolates unusual points quickly in random trees. Normal points take many splits; unusual points take few. That becomes an anomaly score.

**8. Why unsupervised, not supervised?**
I had no labelled "bad IP" training data, so I could not train a classifier. IsolationForest learns what normal looks like from the data itself.

**9. What is contamination=0.1?**
It tells the model to expect about 10% of IPs to be unusual.

**10. Why random_state=42?**
So the result is repeatable — same data, same score, every run. That matters for tests and demos.

**11. How do the rules work?**
5+ failures in 10 minutes is High, 10+ is Critical, odd-hour login from an unusual IP is Medium.

**12. Why use rules AND machine learning?**
Rules are fast and explainable for known attacks. ML can flag unusual behaviour I did not write a rule for. Together they cover more.

**13. How do you decide severity?**
Critical is act now, High is investigate today, Medium is check soon, Low is note it. It is based on failure count, time of day, and whether the IP is known.

**14. What is a false positive here?**
A legitimate user who mistypes a password, or logs in at 3am while travelling, could trigger a Low/Medium alert. That is why the brute-force threshold is 5, not 1.

**15. What is a false negative here?**
An attacker who fails 4 times, waits 11 minutes, then fails 4 more times would stay under the rule. Slow attacks are a known limitation.

**16. How does the dashboard get its numbers?**
It reads SQLite — events and alerts tables. It does not hard-code numbers. If the database is empty, it tells you to run detection first.

**17. What would you do differently in production?**
Live log tailing, more log sources, labelled evaluation with precision/recall, alert deduplication, and authentication on the dashboard.

**18. How did you test it?**
pytest, 12 tests: parser, brute-force should alert, normal login should not, odd-hour should alert Medium, ML ranks the brute-force IP first, database save/load.

**19. What failed during the build?**
See DEVELOPMENT_LOG.md and TEST_RESULTS.md for the real run — I recorded what actually failed and how I fixed it, rather than claiming a clean build.

**20. How would you explain this to a non-technical recruiter?**
"It is a small security monitoring system. It watches login attempts, spots attacks like someone guessing passwords, and shows the most urgent alerts first."

**21. What is a SIEM?**
Security Information and Event Management — a system that collects logs from many sources, analyses them, and raises alerts. This project is a small, single-source version of that idea.

**22. What is brute force?**
Trying many passwords quickly against one account or many accounts, hoping one works. The tell is many failures in a short time from one IP.

**23. What is MITRE ATT&CK, and does this relate?**
A framework of attacker tactics. Brute force is under Credential Access (T1110). My detector covers a basic version of that tactic.

**24. Did AI help you build this?**
Yes — I used AI as a tutor and pair-programmer to draft and debug code. I ran it, tested it, changed thresholds and the dashboard myself, and I can walk through it live.

**25. What did you learn?**
How a SOC workflow actually flows — collect, parse, store, detect, alert, investigate — and that explainable rules plus honest limitations matter more than claiming a perfect model. Also practical Python, pandas grouping, and testing.

## Technical challenges

- **Explaining ML without labels:** I had to learn why unsupervised fits when there is no labelled attack data, and how to explain IsolationForest in plain English.
- **Small data, big claims:** with only 6 IPs, the ML score is illustrative. I had to resist overclaiming and document that honestly.
- **Keeping the dashboard honest:** making it read from the database, not hard-coded numbers, so a demo cannot be faked by editing a chart.
- **Threshold choice:** 5 vs 10 failures is a trade-off between catching attacks and false alarms from normal typos.

## What failed and how I addressed it

See `docs/TEST_RESULTS.md` for the verified run in this VM — exact test counts, the Streamlit smoke-test result, and any error that occurred and its fix. Do not invent a failure story in an interview; quote that file.

## What I learned

- Python, pandas grouping, regex parsing, SQLite, and Streamlit in one working pipeline.
- The SOC workflow: logs → detection → triage by severity → incident history.
- That a portfolio project is trusted when it is small, tested, documented, and honestly limited — not when it claims to be production-ready.
