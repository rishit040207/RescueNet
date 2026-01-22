from flask import Flask, request
import string

app = Flask(__name__)

requests_list = []

# ---------- CLEAN TEXT ----------
def clean_words(msg):
    msg = msg.lower()
    msg = msg.translate(str.maketrans("", "", string.punctuation))
    stopwords = {"the", "is", "at", "to", "due", "for", "and"}
    return set(word for word in msg.split() if word not in stopwords)

# ---------- LOCATION EXTRACTION ----------
def extract_location(msg):
    words = msg.split()
    for i, w in enumerate(words):
        if w.lower() in ["near", "at", "in"]:
            return " ".join(words[i+1:i+4])  # take next 2–3 words
    return "Unknown"

# ---------- SEVERITY SCORING ----------
def calculate_severity(msg):
    msg = msg.lower()
    score = 0

    if "urgent" in msg or "immediately" in msg:
        score += 3
    if "help" in msg or "stuck" in msg:
        score += 2
    if "injured" in msg or "unconscious" in msg:
        score += 4
    if "flood" in msg or "fire" in msg:
        score += 3

    return score

# ---------- DUPLICATE DETECTION ----------
def is_duplicate(msg1, msg2):
    words1 = clean_words(msg1)
    words2 = clean_words(msg2)
    common = words1.intersection(words2)
    return len(common) >= 2

# ---------- DASHBOARD ----------
@app.route("/")
def home():
    html = """
    <h2>RescueNet – Emergency Dashboard</h2>

    <form method="POST" action="/submit">
        <input name="message" placeholder="Enter emergency message" size="60" required>
        <button type="submit">Submit</button>
    </form>

    <h3>Priority List</h3>
    <ul>
    """

    sorted_requests = sorted(
        requests_list,
        key=lambda x: x["severity"],
        reverse=True
    )

    for r in sorted_requests:
        sev = r["severity"]

        if sev >= 7:
            color = "red"
        elif sev >= 4:
            color = "orange"
        else:
            color = "green"

        html += f'<li style="color:{color}">'
        html += f'<b>Severity {sev}</b>: {r["message"]}'
        html += f' <i>[Location: {r["location"]}]</i>'

        if r["count"] > 1:
            html += f" (Reports: {r['count']})"

        html += "</li>"

    html += "</ul>"
    return html

# ---------- SUBMIT ----------
@app.route("/submit", methods=["POST"])
def submit():
    msg = request.form["message"]
    severity = calculate_severity(msg)
    location = extract_location(msg)

    for r in requests_list:
        if is_duplicate(msg, r["message"]):
            r["count"] += 1
            r["severity"] += 1
            return '<a href="/">Duplicate detected – aggregated</a>'

    requests_list.append({
        "message": msg,
        "severity": severity,
        "location": location,
        "count": 1
    })

    return '<a href="/">Go Back</a>'

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

