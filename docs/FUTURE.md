# Future improvements

In priority order — good talking points in an interview:

1. **Live log tailing:** watch `auth.log` as it grows, instead of re-running a batch script.
2. **More log sources:** firewall logs, web server logs, Windows Event Logs.
3. **Better ML evaluation:** labelled data, train/test split, precision, recall, F1, and a confusion matrix.
4. **More features:** login velocity, failed/success ratio per user, geo-location, device fingerprint.
5. **Alert deduplication and suppression:** one alert per IP per hour, with a cooldown.
6. **Email / Slack alerting:** send Critical alerts out of the dashboard.
7. **User allow-list / block-list management in the dashboard.**
8. **Dockerfile:** one-command run with `docker compose up`.
9. **CI with GitHub Actions:** run pytest on every push.
10. **Threat-intel lookup:** check suspicious IPs against a public blocklist (with rate limits and privacy in mind).
