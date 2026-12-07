"""Generate the synthetic log file: python scripts/generate_sample_data.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.generator import write_sample_log

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    count = write_sample_log("data/sample_auth.log")
    print(f"Wrote {count} synthetic log lines to data/sample_auth.log")
