# Test cases

All tests are in `tests/` and run with `python -m pytest -v`.
All use safe, simulated events — no real systems.

## Parser — tests/test_parser.py

| ID | Test | Expected |
|---|---|---|
| P1 | Parse an Accepted line | user=alice, ip=192.168.1.10, success=True |
| P2 | Parse a Failed line | user=root, success=False |
| P3 | Parse a bad line | Returns None, no crash |
| P4 | Count failed by IP | 2 failed, 1 success → count 2 |

## Detector — tests/test_detector.py

| ID | Test | Expected |
|---|---|---|
| D1 | 12 failed logins in 10 min, one IP | Critical alert |
| D2 | 3 normal daytime logins, known IPs | No Critical/High alert |
| D3 | 1 login at 03:05 from unusual IP | Medium alert |
| D4 | ML scores on 4 IPs, one with 20 fails | Table returned, brute-force IP ranked first |

## Alerts — tests/test_alerts.py

| ID | Test | Expected |
|---|---|---|
| A1 | Sort Low, Critical, High | Order Critical, High, Low |
| A2 | Count by severity | Critical 1, High 2, Medium 0, Low 0 |

## Database — tests/test_database.py

| ID | Test | Expected |
|---|---|---|
| DB1 | Save 1 event, load it back | 1 row, user=alice |
| DB2 | Save 1 alert, load it back | 1 row, severity=Critical |

## Manual / simulated scenarios (run via scripts)

| ID | Scenario | Expected | How to check |
|---|---|---|---|
| M1 | Brute force in sample log | Critical alert for 203.0.113.45 | `python scripts/run_detection.py` |
| M2 | Odd-hour login in sample log | Medium alert for 198.51.100.23 | Same as above |
| M3 | Normal user bob, 3 fails | No Critical/High alert for bob's IP | Same as above |
| M4 | Dashboard loads | HTTP 200 on localhost:8501, KPIs match DB | Streamlit smoke test |

## False positives and limitations

- **Bob's 3 failures:** correctly NOT alerted as High/Critical. A rule of "any failure = alert" would be a false positive — we avoid that with a 5-failure threshold.
- **Odd-hour normal user:** if alice logged in at 3am from her normal IP, the current rule would *not* alert (it requires an unusual IP too). That is a trade-off: fewer false alarms, but a real insider odd-hour login could be missed.
- **IsolationForest on 6 IPs:** with so few IPs, the ML score is illustrative, not reliable. A normal IP that is slightly different could score high. See `docs/LIMITATIONS.md`.
- **No test for a real attack:** all attacks here are simulated. Passing these tests proves the code works on the lab data, not that it would catch a real attacker.
