"""Tests for src/log_parser.py — use only synthetic example lines."""
from src.log_parser import count_failed_by_ip, parse_line


def test_parse_accepted_line():
    line = "Dec  6 09:14:22 server sshd[1234]: Accepted password for alice from 192.168.1.10 port 51234 ssh2"
    event = parse_line(line)
    assert event is not None
    assert event["user"] == "alice"
    assert event["ip"] == "192.168.1.10"
    assert event["success"] is True


def test_parse_failed_line():
    line = "Dec  6 03:14:22 server sshd[1234]: Failed password for root from 203.0.113.45 port 51234 ssh2"
    event = parse_line(line)
    assert event is not None
    assert event["user"] == "root"
    assert event["success"] is False


def test_parse_bad_line_returns_none():
    assert parse_line("this is not a log line") is None


def test_count_failed_by_ip():
    events = [
        {"user": "a", "ip": "1.1.1.1", "success": False},
        {"user": "a", "ip": "1.1.1.1", "success": False},
        {"user": "a", "ip": "1.1.1.1", "success": True},
    ]
    assert count_failed_by_ip(events) == {"1.1.1.1": 2}
