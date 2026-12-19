import pytest
from rules import match_line
from analyzer import analyze

@pytest.mark.parametrize("line,expected", [
    ('connect() failed (111: Connection refused) while connecting to upstream', "Upstream down (502)"),
    ('upstream timed out (110: Connection timed out)', "Gateway timeout (504)"),
    ('write() failed (28: No space left on device)', "Disk full"),
    ('Out of memory: Killed process 2210 (python3)', "Out of memory"),
    ('lab-backend.internal could not be resolved (3: Host not found)', "DNS failure"),
    ('SSL_do_handshake() failed (SSL: certificate verify failed)', "SSL / certificate problem"),
    ('app.service: Failed to start: Permission denied', "Permission denied"),
    ('Failed password for root from 185.220.101.5 port 51234 ssh2', "Failed SSH logins"),
    ('bind() to 0.0.0.0:80 failed (98: Address already in use)', "Port already in use"),
    ('1.2.3.4 - - [18/Dec/2026] "GET /old HTTP/1.1" 404 153', "Not found (404)"),
])
def test_each_rule_matches(line, expected):
    rule = match_line(line)
    assert rule is not None
    assert rule["name"] == expected


def test_normal_line_is_ignored():
    assert match_line("GET / HTTP/1.1 200 OK") is None


def test_sample_nginx_log_finds_all_issues():
    lines = open("sample_logs/nginx_error.log").read().splitlines()
    result = analyze(lines)
    names = {i["name"] for i in result["issues"]}
    assert len(result["issues"]) == 6
    assert "Disk full" in names and "Upstream down (502)" in names


def test_high_severity_comes_first():
    lines = open("sample_logs/nginx_error.log").read().splitlines()
    issues = analyze(lines)["issues"]
    assert issues[0]["severity"] == "HIGH"
    assert issues[-1]["severity"] == "LOW"


def test_ticket_summary_for_empty_log():
    assert analyze([])["ticket"] == "No known problems found in this log."
