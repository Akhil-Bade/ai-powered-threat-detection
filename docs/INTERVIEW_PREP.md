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
pytest, 12 tests: parser, brute-force should alert, normal login should not, odd-hour should alert Medium, ML ranks the brute-force IP first in the isolated 4-IP unit test (D4) — on the full 6-IP sample run the odd-hour IP ranks first, see Q26 — database save/load.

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


---

# Expanded interview walkthroughs (added Dec 2026)

These are fuller versions of the 2-minute and 5-minute explanations above,
plus a new 10-minute architecture walkthrough. Practise them out loud with
the dashboard open. All numbers are from the verified lab run in
`docs/TEST_RESULTS.md` — synthetic data only, not production.

## 2-minute explanation (expanded)

> "I built a small SIEM-style threat-detection system in Python, using only
> synthetic log data, so I could learn the SOC workflow hands-on.
>
> It starts with a Linux auth log I generate myself — 434 lines, seeded so
> it is the same every time: mostly normal daytime logins, plus a simulated
> brute-force attack and some odd-hour logins. A regex parser turns each
> line into a row — timestamp, user, IP, success or failure — and stores it
> in SQLite.
>
> Detection is two parts. First, rules I can explain: 5 failed logins in
> 10 minutes is High, 10 is Critical, and a login between midnight and 5am
> from an IP we do not recognise is Medium. Second, an IsolationForest
> model that scores each IP for unusual behaviour, using features like
> failure rate and how many different users the IP tried.
>
> The Streamlit dashboard reads the database and shows the alerts worst
> first. On the lab sample it raised 2 alerts: 1 Critical for the
> brute-force IP, 1 Medium for the odd-hour IP. I have 12 pytest tests,
> and I documented the limits honestly — for example, the ML part only
> has 6 IPs to learn from, so it is a demo, not a production detector."

## 5-minute technical walkthrough

> "The pipeline is: synthetic log → parser → SQLite → features →
> detector (rules + ML) → alerts → dashboard. I will walk it file by file.
>
> First, `src/generator.py` makes the data with seed 42: 400 normal
> logins, daytime, about 92% successful by design; 25 failed logins for
> root and admin from 203.0.113.45 in 9 minutes, starting at 14:02; 6
> odd-hour logins from 198.51.100.23 between 03:05 and 03:40; and 3
> failures from bob mistyping his password. That is 434 lines in total.
> All IPs are documentation ranges and all users are invented, so it is
> safe to put on GitHub.
>
> `src/log_parser.py` uses one regex to pull the month, day, time,
> Accepted or Failed, username, and IP out of each sshd line. If a line
> does not match, `parse_line` returns None and `parse_file` counts it as
> skipped — the run parsed 434 events and skipped 0. Bad lines never
> crash the run.
>
> `src/database.py` stores events in SQLite, in an `events` table, and
> alerts in an `alerts` table. `save_events` deletes the old rows first,
> so re-running detection does not duplicate them.
>
> `src/features.py` groups events by IP with pandas and calculates five
> numbers per IP: total attempts, failed count, failure rate, distinct
> users tried, and night attempts. The brute-force IP has 25 failed, 0
> successful, failure rate 1.0, and 2 distinct users. A normal IP has
> roughly 100 attempts, a failure rate around 0.08, and 5 distinct users.
>
> `src/detector.py` is the core. `rule_based_alerts` scans each IP,
> finds the worst 10-minute window with `failed_in_window`, and applies
> the thresholds: 10+ is Critical, 5+ is High, odd-hour from an unusual
> IP is Medium, and an unusual IP with 2–4 failures is Low. Then
> `ml_anomaly_scores` runs IsolationForest with contamination 0.1 and
> random_state 42, and flips the score with `-decision_function` so a
> higher score means more suspicious. `detect_all` also adds a High alert
> for the top-scoring IP if its score is above 0.05 and no rule already
> covers it — that did not fire on the full sample, because the top IP
> already had a Medium alert.
>
> On the sample run, the rules raised 1 Critical — 203.0.113.45, 25
> failed logins in 10 minutes — and 1 Medium — 198.51.100.23, odd-hour
> login. The ML scores on the full 6-IP sample were: 198.51.100.23 at
> 0.017284, then 203.0.113.45 at −0.017284. I will say that plainly: the
> ML ranking did not put the brute-force IP first on the full sample.
> The rules still caught it correctly, and in the isolated 4-IP unit
> test the brute-force IP does rank first. With only 6 IPs, the model
> has very little to learn from — that is a documented limitation, not
> a bug I hid.
>
> `app.py` is the Streamlit dashboard. It loads events and alerts from
> SQLite — it does not hard-code numbers — and shows KPIs, an alerts
> table you can filter by severity, suspicious IPs, failed logins by
> hour, a timeline, and incident history. A smoke test returned HTTP 200
> on localhost:8501.
>
> Testing: 12 pytest tests, all passing — parser, detector, alerts,
> database. One real failure during the build: the first run created 3
> alerts because the brute-force IP got both a Critical and a Low alert.
> I fixed the Low branch to only fire when 2 ≤ worst < 5, re-ran, got
> 2 alerts, and the tests still passed."

## 10-minute detailed architecture explanation

Use this when an interviewer asks you to go deep, or to "whiteboard" the
system. Walk the diagram in `docs/architecture.png` as you talk, and have
the code open.

**Minutes 0–2 — Why this shape, and what it is not.**
"This is a batch, single-source, lab SIEM. One log file in, alerts out,
dashboard on top. It is not real-time, not multi-source, and not
production. I chose that shape on purpose: a beginner can run it with
`python` and `streamlit`, no server, no cloud, no real data. The trade-off
is explicit in `docs/LIMITATIONS.md`. The data flow is: synthetic auth.log
→ parser → SQLite → features → two detectors → alerts → dashboard. The
dashboard also reads the events table directly for charts, so there are
two read paths from the same database, and no numbers are hard-coded in
the dashboard."

**Minutes 2–4 — Ingestion and storage.**
"`src/generator.py` is the only data source, and it is seeded with
`seed=42`, so the log is identical on every run — that is what makes the
demo and the tests repeatable. It writes sshd-style lines with a helper
`_line()`. The parser, `src/log_parser.py`, is one compiled regex,
`LOG_PATTERN`, plus a month-name map. It returns a dict with timestamp,
user, IP, success, service, and the raw line, or None for a line that
does not match. `parse_file` returns `(events, skipped)` — the verified
run was 434 events, 0 skipped. Storage is `src/database.py`: two tables,
`events` and `alerts`, created with `CREATE TABLE IF NOT EXISTS`. Inserts
use parameterised queries (`?` placeholders), not string formatting.
`save_events` deletes both tables first, which is the deduplication
strategy for this lab — crude, but it means a re-run is clean. A
production system would use upserts or an event ID instead."

**Minutes 4–6 — Features and the two detectors.**
"`src/features.py` is the bridge between text logs and numbers. It makes
a pandas DataFrame, derives `hour`, `is_night` (00:00–05:00), and
`is_failed`, then groups by IP. Five features per IP: `total_attempts`,
`failed_count`, `failure_rate`, `distinct_users`, `night_attempts`.
`distinct_users` matters because a brute-force attacker tries root,
admin, test — many users — while a normal user is one user. Those five
columns are `FEATURE_COLUMNS`, the exact input to the model.
`src/detector.py` has three public functions. `failed_in_window` counts
failures for one IP in the N minutes before a timestamp — a sliding
window, evaluated at each failed event, keeping the worst count and its
time. `rule_based_alerts` applies the thresholds per IP and the odd-hour
rule. Note the ordering: Critical and High are `if/elif`, so one IP gets
at most one brute-force alert; the Low branch is a separate `elif` on
the odd-hour check, and it only fires when `2 <= worst < 5` — that guard
is the fix for the duplicate-alert bug. `KNOWN_IPS` is a hard-coded set
of four office IPs; 'unusual' means 'not in that set', and I say that
out loud because it is not threat intelligence."

**Minutes 6–8 — The ML part, honestly.**
"`ml_anomaly_scores` builds the feature table, returns an empty table
if there are fewer than 3 IPs instead of crashing, then fits
`IsolationForest(contamination=0.1, random_state=42)`. Contamination
tells it to expect about 10% unusual IPs; random_state makes it
repeatable. IsolationForest builds random trees, splitting on a random
feature and a random split point, and measures how quickly each IP can
be isolated — unusual IPs isolate in few splits. `decision_function`
is high for normal, so I flip it with a minus sign, and sort descending,
so the top row is the most suspicious. `detect_all` runs rules first,
then ML, then adds a High alert for the top IP only if its score is
above 0.05 and no rule already covers it. On the full sample the top
score was 0.017284 for the odd-hour IP, and the brute-force IP scored
−0.017284 — so the ML-only High alert did not fire, and the rules did
the work. In the isolated unit test with 4 IPs and a 20-failure IP, the
brute-force IP does rank first. The difference is the sample: 6 IPs is
too little for the model to learn a reliable 'normal'. If I had more
data, I would add labelled evaluation — precision, recall, F1 — and a
train/test split, and I would not trust a ranking without it."

**Minutes 8–10 — Presentation, testing, and what is next.**
"`src/alerts.py` is small on purpose: a severity order map and two
helpers, `sort_alerts` (worst first) and `count_by_severity`. The
dashboard, `app.py`, loads events and alerts from SQLite, stops with a
warning if there are no events, and renders four KPI metrics, a
severity-filtered alerts table, a bar chart of failed logins by IP, a
failed-by-hour chart (24 hours, missing hours filled with 0), a
success-vs-failure timeline, and the incident history table. Testing is
12 pytest tests across four files — parser, detector, alerts, database —
listed in `docs/TEST_CASES.md` with IDs P1–P4, D1–D4, A1–A2, DB1–DB2.
The manual scenarios M1–M4 are the sample-log run and the HTTP 200
smoke test. If I had another week, the first three changes would be:
live log tailing instead of a batch re-run, labelled evaluation of the
ML detector, and a real dashboard screenshot taken on my own machine —
the headless VM could not take one, so I did not fake one. The longer
list is in `docs/FUTURE.md`."

## Questions 26–30 (added Dec 2026 — total now 30)

**26. You said the ML ranks the brute-force IP first — is that true on the full sample?**
No — and I need to be precise about scope. On the full 6-IP sample run,
the odd-hour IP 198.51.100.23 scored highest (0.017284) and the
brute-force IP 203.0.113.45 scored −0.017284. In the isolated unit test
`test_ml_scores_return_a_table` (4 IPs, one with 20 failures), the
brute-force IP does rank first. Both are true, in different scopes.
The rules still caught the brute force correctly as Critical. The
lesson is that with only 6 IPs the ML ranking is illustrative, not
reliable — which is why I never claim an accuracy number for it.

**27. What was the duplicate-alert bug, exactly?**
The first detection run created 3 alerts: the brute-force IP got a
Critical alert *and* a Low alert for the same behaviour. The cause was
in `rule_based_alerts()`: the Low branch (`unusual_ip`) fired even when
a High or Critical alert already existed for that IP. The fix was to
make Low fire only when `2 <= worst < 5`. After the fix, the run created
2 alerts (Critical 1, Medium 1) and all 12 pytest tests still passed.
I found it by reading the run output, not by a test failing — the
existing tests did not cover that combination, which is itself a lesson.

**28. Walk me through how you would investigate the Critical alert live.**
First, open the dashboard and read the alert: 203.0.113.45, 25 failed
logins in 10 minutes, rule `brute_force_10`, at 14:02. Then check the
failed-logins-by-hour chart — there is a spike at 14:00. Then the
suspicious-IPs table: 25 failures from that one IP, 0 successes, users
root and admin, failure rate 1.0. Then check the known-IP list: it is
not one of the four office IPs. Then the timeline: the failures are
clustered in 9 minutes, about 22 seconds apart, which looks automated,
not a person typing. In a real SOC the next steps would be: check
whether any login from that IP succeeded, check the same IP in other
logs, and block or escalate per playbook. In this lab there is no other
log source and no blocking — that is a limit I state, not a step I
pretend to do.

**29. What happens if the input is bad — a malformed line, an empty database, or only 1 IP?**
A malformed line: `parse_line` returns None, `parse_file` counts it in
`skipped` and keeps going — the verified run skipped 0, but the test
`test_parse_bad_line_returns_none` covers the case. An empty database:
`app.py` shows a warning telling the user to run
`generate_sample_data.py` and `run_detection.py` first, and stops —
it never shows invented numbers. Only 1 or 2 IPs: `ml_anomaly_scores`
returns an empty DataFrame instead of crashing, because IsolationForest
cannot learn from that little data. Re-running detection: `save_events`
clears the events and alerts tables first, so a re-run does not
duplicate rows — but it also wipes the previous incident history, which
is a lab trade-off, not a production design.

**30. What would you change before showing this to a SOC hiring manager?**
Three things, in order. First, take a real dashboard screenshot on my
own machine and add it to `docs/screenshots/` — the VM could not take
one, and I will not fake one. Second, add labelled evaluation for the ML
detector — a train/test split and precision/recall — so I can say
something measured about it, or say honestly that it cannot be measured
on 6 IPs. Third, add live log tailing so the dashboard refreshes without
a manual re-run. Longer term, the list in `docs/FUTURE.md`: more log
sources, alert deduplication with a cooldown, email/Slack alerting for
Critical alerts, a Dockerfile, and CI running pytest on every push.
And I would not change the honest parts — the limitations section stays.

## Troubleshooting examples (real, from this codebase)

Use these when an interviewer asks "what went wrong?" — each one is
grounded in the actual code or the verified run.

1. **"The dashboard says 'No events found'."**
   Cause: `data/security.db` is empty or was never created — the
   dashboard reads the database, it does not generate data. Fix: run
   `python scripts/generate_sample_data.py` then
   `python scripts/run_detection.py`, then refresh. Do not edit the
   dashboard to show fake numbers.
2. **"Detection created 3 alerts, and one IP has two of them."**
   That was the duplicate-alert bug (see Q27). Cause: the Low branch
   fired alongside Critical. Fix: Low only when `2 <= worst < 5`.
   Verify by re-running `run_detection.py` — expect 2 alerts.
3. **"The ML top score is not the brute-force IP."**
   Not a bug on the full sample (see Q26). The model has 6 IPs to learn
   from. Check the rules output first — the Critical alert is the
   reliable signal here — and check the isolated unit test D4, where
   the brute-force IP does rank first.
4. **"A test fails after I change a threshold."**
   Expected: thresholds are in the tests' assumptions. For example,
   changing 10 → 8 in `detector.py` changes what `test_brute_force_
   triggers_critical` (12 failures) expects only if you also change the
   test data. Re-read the failing test, decide whether the code or the
   test is wrong, and do not just delete the test to make it green.
5. **"The parser skipped lines."**
   Check the skipped count printed by `run_detection.py`. A skipped line
   is one that does not match the sshd regex in `src/log_parser.py` —
   for example, a different service name or a different log format.
   That is by design: skip and count, never crash. If many lines are
   skipped, the log format does not match the parser's assumption.
6. **"Streamlit will not start / port 8501 is in use."**
   A previous Streamlit process may still be running (in the VM run, the
   server was started in the background and then killed after the HTTP
   200 check). Stop the old process, or start on another port with
   `streamlit run app.py --server.port 8502`. The dashboard has no
   authentication — do not expose it on a public network.

## Real implementation challenges (expanded)

- **Explaining ML without labels** (see original section): unsupervised
  fits because there is no labelled "bad IP" training data; the hard
  part was explaining IsolationForest in plain English without
  pretending it was a classifier.
- **Small data, big claims:** only 6 IPs. The ML score is illustrative.
  The discipline was to document that honestly in `docs/LIMITATIONS.md`
  and in every summary, instead of quoting the one ranking that looked
  good (the isolated unit test) and hiding the full-sample ranking.
- **The duplicate-alert bug:** a logic error where two branches could
  fire for the same IP. It was caught by reading the actual run output
  (3 alerts, not the expected 2), not by a test — which showed a gap in
  test coverage for alert combinations.
- **Keeping the dashboard honest:** making it read from the database,
  not hard-coded numbers, so a demo cannot be faked by editing a chart
  — and accepting that this means there is no dashboard screenshot
  until someone runs it in a real browser and takes one.
- **Threshold choice:** 5 vs 10 failures is a trade-off between catching
  attacks and false alarms from normal typos, and it is easy to get
  wrong in either direction. The sample run is the evidence: bob's 3
  failures correctly raised no High/Critical alert; 25 failures raised
  Critical. The slow-attack gap (4 + wait + 4) remains.
- **Reproducibility:** the generator, the model (`random_state=42`),
  and the tests all need to give the same result on every run, or the
  demo and the tests cannot be trusted. Seed 42 in the generator and
  random_state 42 in the model are deliberate, and both are documented.

## Limitations and future enhancements (summary)

Full lists: `docs/LIMITATIONS.md` and `docs/FUTURE.md`. Say these out
loud in an interview — they are strengths, not admissions of failure.

**Limitations (8, from `docs/LIMITATIONS.md`):**
1. Synthetic data only — 434 lines, 6 IPs; not tested on real logs.
2. Tiny ML training set — IsolationForest on 6 IPs is a demo.
3. No real-time detection — re-run `run_detection.py` to refresh.
4. Simple rules can be bypassed — 4 failures, wait 11 minutes, 4 more.
5. No authentication on the dashboard — do not expose publicly.
6. No IP reputation / threat intelligence — "unusual" only means "not
   in a hard-coded list of 4 office IPs".
7. False positives are possible — a travelling user or a wrong-password
   script could trigger Medium/Low.
8. No alert deduplication beyond one alert per IP per rule — re-running
   after clearing the DB is clean; the script clears the tables first.

**Future enhancements (in priority order, from `docs/FUTURE.md`):**
1. Live log tailing. 2. More log sources (firewall, web, Windows Event
   Logs). 3. Labelled ML evaluation (precision, recall, F1, confusion
   matrix). 4. More features (login velocity, geo-location, device
   fingerprint). 5. Alert deduplication and suppression with a cooldown.
   6. Email/Slack alerting for Critical alerts. 7. Allow-list/block-list
   management in the dashboard. 8. Dockerfile. 9. CI with GitHub Actions
   running pytest on every push. 10. Threat-intel lookup for suspicious IPs.
