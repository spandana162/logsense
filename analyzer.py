import os
from collections import OrderedDict
from rules import match_line

SEV_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}


def analyze(lines):
    groups = OrderedDict()
    for n, line in enumerate(lines, 1):
        rule = match_line(line)
        if not rule:
            continue
        g = groups.setdefault(rule["name"], {"name": rule["name"], "severity": rule["severity"],
                                              "cause": rule["cause"], "fix": rule["fix"],
                                              "count": 0, "first_line": n, "examples": []})
        g["count"] += 1
        if len(g["examples"]) < 3:
            g["examples"].append(f"{n}: {line.strip()[:220]}")
    issues = sorted(groups.values(), key=lambda g: (SEV_ORDER[g["severity"]], -g["count"]))
    return {"total_lines": len(lines), "issues": issues, "ticket": make_ticket(issues)}


def make_ticket(issues):
    if not issues:
        return "No known problems found in this log."
    top = issues[0]
    lines = [f"Summary: {top['name']} ({top['severity']}) - seen {top['count']} time(s).",
             f"Likely cause: {top['cause']}",
             f"First step: {top['fix']}"]
    if len(issues) > 1:
        lines.append("Other issues: " + ", ".join(f"{i['name']} x{i['count']}" for i in issues[1:]))
    return "\n".join(lines)


def ai_summary(lines, result):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return None
    try:
        import google.generativeai as genai
        genai.configure(api_key=key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        sample = "\n".join(e for i in result["issues"] for e in i["examples"])[:4000]
        prompt = ("You are a cloud support engineer. In 5 short bullet points in simple English, explain "
                  "what went wrong in these log lines, the most likely root cause, and the next 3 commands "
                  "to run on a Linux server.\n\n" + sample)
        return model.generate_content(prompt).text
    except Exception as e:
        return f"(AI summary not available: {e})"
