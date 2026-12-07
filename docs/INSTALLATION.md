# Installation guide

## You need

- Python 3.12 (3.10+ should also work)
- `pip`, `git`
- A terminal. No Docker, no cloud account, no paid tools.

## Steps

```bash
git clone <your-repo-url>
cd ai-powered-threat-detection

python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## Run it

```bash
python scripts/generate_sample_data.py
# Wrote 434 synthetic log lines to data/sample_auth.log

python scripts/run_detection.py
# Parsed 434 events, created 2 alerts: Critical 1 (brute force, 203.0.113.45),
# Medium 1 (odd-hour, 198.51.100.23). Top ML anomaly IP is 198.51.100.23 — see TEST_RESULTS.md.

streamlit run app.py
# Open http://localhost:8501
```

## Run the tests

```bash
python -m pytest -v
```

## If pip is slow

scikit-learn and Streamlit are large. Allow a few minutes on first install.
If you are offline, the code will not install — you need internet for `pip install` once.

## If Streamlit will not start

- Check you are in the project folder and the venv is activated (`which python` should point to `.venv/bin/python`).
- Check the port is free: `streamlit run app.py --server.port 8502`
- Check the database exists: `ls data/security.db` — if missing, run `run_detection.py` first.
