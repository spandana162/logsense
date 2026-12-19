# LogSense - Smart Log Analyzer for Support Tickets

![tests](https://github.com/spandana162/logsense/actions/workflows/tests.yml/badge.svg)

Reading long server logs is slow. LogSense reads Linux and Nginx logs, finds known problems
(disk full, out of memory, 502/504 errors, DNS failures, SSL errors, permission issues,
brute-force SSH logins), groups them, and writes a short **support-ticket summary** with the
likely cause and the first command to run. It can also **watch a log file in real time**
(like `tail -f`) and flag new errors the second they appear. An optional AI mode explains the
errors in plain English.

**Tech:** Python, Flask, Regex, Server-Sent Events (real-time), Gemini API (optional), Linux

## Features
- Upload a log -> issues grouped by severity (HIGH / MEDIUM / LOW) with cause + fix
- Auto-generated ticket summary you can paste into a support case
- Live mode: streams new error lines from `/var/log/nginx/error.log` to the browser
- 10 rules covering common cloud server problems (see `rules.py`)

## Tests
14 unit tests (pytest) cover every error rule, severity order and the ticket summary.
They run automatically on every push with GitHub Actions (`.github/workflows/tests.yml`).
```bash
pip install pytest
pytest -v
```

## Run it
```bash
pip install -r requirements.txt
python app.py            # http://localhost:8100
# try it with sample_logs/nginx_error.log and sample_logs/auth.log
```
Live mode on a server:  `WATCH_FILE=/var/log/nginx/error.log python app.py`

## Screenshots
**Upload a log -> issues grouped by severity with cause and fix:**

![upload](screenshots/upload.png)

**Live mode - new error lines flagged the moment they are written to the log:**

![live](screenshots/live.png)
