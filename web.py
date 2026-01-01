# web.py (versi pisah file HTML + CSS)
from flask import Flask, render_template, url_for  # render_template untuk baca file HTML

app = Flask(__name__)

@app.route('/')
def dashboard():
    # Baca alerts.txt (10 terakhir, terbaru di atas)
    try:
        with open('alerts.txt', 'r') as f:
            alerts = [a.strip() for a in f.readlines()[-10:]]
            alerts = list(reversed(alerts))  # Reversed biar terbaru di atas
    except:
        alerts = []

    # Baca parsed_logs.txt (30 terakhir)
    try:
        with open('parsed_logs.txt', 'r') as f:
            logs = [l.strip() for l in f.readlines()[-30:]]
            logs = list(reversed(logs))
    except:
        logs = []

    # Render file HTML dari folder templates
    return render_template('index.html', alerts=alerts, logs=logs)