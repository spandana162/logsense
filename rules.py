"""Known error patterns a support engineer sees often, with likely cause and first fix to try."""
import re

RULES = [
    {"name": "Disk full", "severity": "HIGH",
     "pattern": r"No space left on device|disk (is )?full",
     "cause": "The server's disk is full, so apps cannot write files or logs.",
     "fix": "Run `df -h` and `du -xh / --max-depth=2 | sort -rh | head` to find big files; delete old logs or resize the disk."},
    {"name": "Out of memory", "severity": "HIGH",
     "pattern": r"Out of memory|oom-kill|Killed process|MemoryError",
     "cause": "The system ran out of RAM and killed a process.",
     "fix": "Check `free -m` and `top`; find the process using most memory; add swap or a bigger instance."},
    {"name": "Upstream down (502)", "severity": "HIGH",
     "pattern": r"connect\(\) failed .*Connection refused|upstream prematurely closed|\" 502 ",
     "cause": "Nginx is running but the app behind it is not answering.",
     "fix": "Check `docker ps -a` / `systemctl status <app>`; read the app logs; restart the app."},
    {"name": "Gateway timeout (504)", "severity": "MEDIUM",
     "pattern": r"upstream timed out|\" 504 ",
     "cause": "The app is too slow to respond in time.",
     "fix": "Check app CPU/memory and slow database queries; raise proxy_read_timeout only as a last step."},
    {"name": "DNS failure", "severity": "MEDIUM",
     "pattern": r"could not be resolved|Name or service not known|Temporary failure in name resolution|NXDOMAIN",
     "cause": "A hostname could not be turned into an IP address.",
     "fix": "Check the hostname spelling; test with `nslookup`/`dig`; check /etc/resolv.conf."},
    {"name": "SSL / certificate problem", "severity": "MEDIUM",
     "pattern": r"certificate (has )?expired|SSL_do_handshake\(\) failed|certificate verify failed|SSL routines",
     "cause": "The TLS certificate is expired, wrong for this domain, or not trusted.",
     "fix": "Check with `openssl s_client -connect host:443`; renew with `certbot renew`."},
    {"name": "Permission denied", "severity": "MEDIUM",
     "pattern": r"Permission denied|EACCES|Operation not permitted",
     "cause": "A process does not have rights to a file, folder or port.",
     "fix": "Check owner and permissions with `ls -l`; fix with `chown`/`chmod`; ports below 1024 need root."},
    {"name": "Failed SSH logins", "severity": "MEDIUM",
     "pattern": r"Failed password for|Invalid user|authentication failure",
     "cause": "Someone is trying wrong passwords - possibly a brute-force attack.",
     "fix": "Use SSH keys only, disable password login, limit port 22 in the security group, add fail2ban."},
    {"name": "Port already in use", "severity": "LOW",
     "pattern": r"Address already in use|bind\(\) to .* failed",
     "cause": "Another program is already using this port.",
     "fix": "Find it with `sudo ss -tlnp | grep <port>`; stop it or change the port."},
    {"name": "Not found (404)", "severity": "LOW",
     "pattern": r"\" 404 ",
     "cause": "A page or file was requested that does not exist.",
     "fix": "Check the URL, the Nginx root/location settings and that the file was deployed."},
]
for r in RULES:
    r["regex"] = re.compile(r["pattern"], re.IGNORECASE)


def match_line(line):
    for r in RULES:
        if r["regex"].search(line):
            return r
    return None
