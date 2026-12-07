"""
log_parser.py — read Linux-style auth log lines and turn them into rows.

Example lines we can parse (all synthetic — no real logs here):
  Dec  6 09:14:22 server sshd[1234]: Accepted password for alice from 192.168.1.10 port 51234 ssh2
  Dec  6 03:14:22 server sshd[1234]: Failed password for root from 203.0.113.45 port 51234 ssh2

Each line becomes a dict like:
  {"timestamp": datetime, "user": "alice", "ip": "192.168.1.10",
   "success": True, "service": "sshd", "raw": "<original line>"}

If a line does not match, we skip it and count it — we never crash
on one bad line.
"""

import re
from datetime import datetime

# A regular expression is a pattern. This one looks for:
# month, day, time, then "Accepted" or "Failed", then user, then IP.
LOG_PATTERN = re.compile(
    r"^(?P<month>\w{3})\s+(?P<day>\d+)\s+(?P<time>\d{2}:\d{2}:\d{2})"
    r".*sshd\[\d+\]:\s+(?P<result>Accepted|Failed) password for "
    r"(?P<user>\S+) from (?P<ip>\d+\.\d+\.\d+\.\d+)"
)

MONTHS = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}


def parse_line(line, year=2026):
    """Parse one log line. Return a dict, or None if it does not match."""
    match = LOG_PATTERN.search(line.strip())
    if not match:
        return None

    parts = match.groupdict()
    month = MONTHS.get(parts["month"], 1)
    day = int(parts["day"])
    hour, minute, second = map(int, parts["time"].split(":"))

    return {
        "timestamp": datetime(year, month, day, hour, minute, second),
        "user": parts["user"],
        "ip": parts["ip"],
        "success": parts["result"] == "Accepted",
        "service": "sshd",
        "raw": line.strip(),
    }


def parse_file(path, year=2026):
    """Parse a whole log file. Return (events, skipped_count)."""
    events = []
    skipped = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            event = parse_line(line, year=year)
            if event is None:
                skipped += 1
            else:
                events.append(event)
    return events, skipped


def count_failed_by_ip(events):
    """Count failed logins per IP. Useful for the dashboard."""
    counts = {}
    for event in events:
        if not event["success"]:
            counts[event["ip"]] = counts.get(event["ip"], 0) + 1
    return counts


def count_failed_by_user(events):
    """Count failed logins per user."""
    counts = {}
    for event in events:
        if not event["success"]:
            counts[event["user"]] = counts.get(event["user"], 0) + 1
    return counts
