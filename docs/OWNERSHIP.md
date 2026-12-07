# How to make this yours and prove it

Recruiters do not just want a repo link. They want to know *you* built it, understand it, and can change it. Use this checklist.

## 1. Run it yourself, on your own machine

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_sample_data.py
python scripts/run_detection.py
python -m pytest -v
streamlit run app.py
```

If it breaks on your machine, fix it there and commit the fix. That debugging is part of owning it.

## 2. Make 5 small personal changes — and commit each one separately

Do these one at a time, from your own machine, with your own git identity:

1. Change the brute-force threshold in `src/detector.py` (try 5 → 4, or 10 → 8) and re-run the tests. Note what changed.
2. Add your own username to the normal users in `src/generator.py` and regenerate the sample log.
3. Change the dashboard title or port in `app.py` (e.g. port 8502).
4. Add one new rule — for example, "3 failed logins for the same user from 2 different IPs in 10 minutes".
5. Change a chart — for example, failed logins by user instead of by hour.

Commit each with a clear message, e.g. `git commit -m "Change brute-force threshold to 4"`. Those commits, in your name, are the proof you worked on it after the first version.

## 3. Be able to explain every file in 30 seconds

Use the cheat sheet in `docs/INTERVIEW_PREP.md`. Practice out loud:
- `log_parser.py` — "turns a text log line into a row with time, user, IP, success"
- `detector.py` — "rules for brute force, plus IsolationForest for unusual IPs"
- `app.py` — "reads the database and shows KPIs, alerts and charts"

If you cannot explain a file, do not claim you wrote it alone — say you used AI as a tutor and then learned it. See below.

## 4. Never claim code you cannot explain

If a recruiter asks about a line and you do not know, say: "I used AI to help draft that part, I tested it, and here is what I understand it does…" — then explain what you *do* understand. That is far more credible than bluffing.

## 5. What to say if asked "did AI help you?"

Honest answer, say it in your own words:

> "Yes — I used AI as a tutor and pair-programmer. It helped me draft the first version and debug errors. I ran every script myself, read the code, changed the thresholds and the dashboard, ran the tests, and I can walk through the whole flow live — from a log line, to the database, to the detector, to the alert on the dashboard. I did not copy a finished project and paste it on GitHub."

## Git identity — change this before pushing

The starter commits in this repo use a placeholder identity. Before you push, set your own:

```bash
git config user.name "Your Name"
git config user.email "you@example.com"
# use the email on your GitHub account
```

Future commits will then be in your name.
