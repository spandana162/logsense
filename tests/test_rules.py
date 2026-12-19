from analyzer import analyze
from rules import match_line


def test_detects_502():
    r = match_line('connect() failed (111: Connection refused) while connecting to upstream')
    assert r["name"] == "Upstream down (502)"


def test_detects_disk_full():
    assert match_line('write() failed (28: No space left on device)')["severity"] == "HIGH"


def test_detects_ssh_bruteforce():
    assert match_line('Failed password for root from 1.2.3.4 port 22 ssh2')["name"] == "Failed SSH logins"


def test_normal_line_is_ignored():
    assert match_line('GET /index.html 200 OK') is None


def test_sample_nginx_log():
    lines = open("sample_logs/nginx_error.log").read().splitlines()
    result = analyze(lines)
    names = [i["name"] for i in result["issues"]]
    assert len(names) == 6
    assert names[0] == "Upstream down (502)"   # HIGH issues come first
    assert result["ticket"].startswith("Summary:")
