"""
generator.py — make SYNTHETIC log data for safe testing.

Why synthetic?
- Real logs contain real usernames, IPs and passwords. We never use those.
- All IPs here are from documentation ranges (192.168.x.x,
  203.0.113.x, 198.51.100.x) that are reserved for examples.
- All users are made-up: alice, bob, carol, dave, root, admin.

What it creates:
- Normal daytime logins (most lines) — should NOT trigger alerts.
- A brute-force attack: many failed logins for root/admin
  from 203.0.113.45 in a few minutes — SHOULD trigger High/Critical.
- Odd-hour logins at 2-4am from an unusual IP — SHOULD trigger Medium.
- A few failed logins from a normal user — should stay Low / no alert.

Run it from the project folder:
    python scripts/generate_sample_data.py
"""

import random
from datetime import datetime, timedelta

NORMAL_USERS = ["alice", "bob", "carol", "dave", "emma"]
NORMAL_IPS = ["192.168.1.10", "192.168.1.11", "192.168.1.12", "10.0.0.5"]
BRUTE_FORCE_IP = "203.0.113.45"
ODD_HOUR_IP = "198.51.100.23"


def _line(when, success, user, ip):
    """Build one sshd-style log line."""
    result = "Accepted" if success else "Failed"
    # Example: Dec  6 09:14:22 server sshd[1234]: Accepted password for alice from 192.168.1.10 port 51234 ssh2
    return (
        f"{when.strftime('%b %e %H:%M:%S')} server sshd[1234]: "
        f"{result} password for {user} from {ip} port 51234 ssh2"
    )


def generate_events(seed=42, total_normal=400):
    """Return a list of log lines. Seeded, so the output is the same every run."""
    random.seed(seed)
    lines = []
    base = datetime(2026, 12, 6, 8, 0, 0)

    # 1) Normal logins: daytime, 8am-6pm, mostly successful.
    for i in range(total_normal):
        when = base + timedelta(minutes=random.randint(0, 600))
        user = random.choice(NORMAL_USERS)
        ip = random.choice(NORMAL_IPS)
        success = random.random() > 0.08  # 92% succeed, 8% fail (typos happen)
        lines.append(_line(when, success, user, ip))

    # 2) Brute force: 25 failed logins for root/admin in 9 minutes.
    attack_start = datetime(2026, 12, 6, 14, 2, 0)
    for i in range(25):
        when = attack_start + timedelta(seconds=i * 22)
        user = "root" if i % 2 == 0 else "admin"
        lines.append(_line(when, False, user, BRUTE_FORCE_IP))

    # 3) Odd-hour logins: 3am, unusual IP, user alice.
    for i in range(6):
        when = datetime(2026, 12, 6, 3, 5, 0) + timedelta(minutes=i * 7)
        lines.append(_line(when, i % 3 == 0, "alice", ODD_HOUR_IP))

    # 4) A few normal failures: bob mistypes his password 3 times.
    for i in range(3):
        when = datetime(2026, 12, 6, 11, 20, 0) + timedelta(minutes=i)
        lines.append(_line(when, False, "bob", "192.168.1.11"))

    # Sort by time, so the log reads like a real log file.
    lines.sort()
    return lines


def write_sample_log(path="data/sample_auth.log", seed=42):
    """Write the synthetic log to a file. Return how many lines were written."""
    lines = generate_events(seed=seed)
    with open(path, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")
    return len(lines)
