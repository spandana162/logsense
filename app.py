import os, time
from dotenv import load_dotenv
from flask import Flask, Response, jsonify, render_template, request
from analyzer import analyze, ai_summary
from rules import match_line
load_dotenv()

app = Flask(__name__)
WATCH_FILE = os.getenv("WATCH_FILE", "/var/log/nginx/error.log")


@app.route("/")
def home():
    return render_template("index.html", watch_file=WATCH_FILE)


@app.route("/analyze", methods=["POST"])
def analyze_upload():
    text = request.files["log"].read().decode("utf-8", errors="ignore")
    lines = text.splitlines()
    result = analyze(lines)
    result["ai"] = ai_summary(lines, result)
    return jsonify(result)


@app.route("/live")
def live():
    """Server-Sent Events: follow a log file like `tail -f` and push matching lines to the browser."""
    def stream():
        if not os.path.exists(WATCH_FILE):
            yield f"data: File not found: {WATCH_FILE}\n\n"
            return
        with open(WATCH_FILE, errors="ignore") as f:
            f.seek(0, 2)  # start at the end, only new lines
            while True:
                line = f.readline()
                if not line:
                    time.sleep(0.5)
                    continue
                rule = match_line(line)
                if rule:
                    yield f"data: [{rule['severity']}] {rule['name']} -> {line.strip()[:200]}\n\n"
    return Response(stream(), mimetype="text/event-stream")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8100, threaded=True)
