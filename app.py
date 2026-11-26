"""
Cloud-ready Sabarimala availability monitor (monitor-only).

Deploy this on a trusted host only after checking the portal's terms.
It uses a normal HTTP GET at a conservative interval; it does not log in,
handle credentials/OTP/CAPTCHA, automate browser actions, select/hold slots,
submit bookings, or make payments.

Important: many modern portals render calendar data client-side or require
authenticated API calls. This generic monitor may therefore report "unknown".
Do not reverse-engineer private endpoints or increase polling frequency.
"""
import os
import time
import logging
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from flask import Flask, jsonify, render_template_string

PORTAL_URL = os.getenv("PORTAL_URL", "https://sabarimalaonline.org/")
CHECK_INTERVAL = max(60, int(os.getenv("CHECK_INTERVAL_SECONDS", "300")))
KEYWORDS = tuple(
    x.strip().lower()
    for x in os.getenv("AVAILABILITY_KEYWORDS", "available,slots available").split(",")
    if x.strip()
)
USER_AGENT = "AvailabilityStatusMonitor/1.0 (manual-use; contact administrator)"

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
state = {
    "checked_at": None,
    "status": "not_checked",
    "matches": [],
    "http_status": None,
    "note": "Generic page-text check only; it may not see JavaScript-rendered calendar data."
}

def check_once():
    parsed = urlparse(PORTAL_URL)
    if parsed.scheme != "https" or parsed.netloc != "sabarimalaonline.org":
        state.update(status="blocked", note="Only the official Sabarimala HTTPS domain is allowed.")
        return
    try:
        response = requests.get(
            PORTAL_URL,
            headers={"User-Agent": USER_AGENT},
            timeout=20,
        )
        response.raise_for_status()
        content = response.text.lower()
        matches = [word for word in KEYWORDS if word in content]
        state.update(
            checked_at=datetime.now(timezone.utc).isoformat(),
            status="possible_indicator" if matches else "no_text_indicator",
            matches=matches,
            http_status=response.status_code,
            note=(
                "Possible text indicator found; manually verify on the official calendar."
                if matches else
                "No configured text indicator found. This does not prove slots are unavailable."
            ),
        )
    except requests.RequestException as exc:
        state.update(
            checked_at=datetime.now(timezone.utc).isoformat(),
            status="error",
            matches=[],
            http_status=None,
            note=f"Request failed: {exc.__class__.__name__}",
        )

@app.get("/")
def dashboard():
    return render_template_string("""
    <!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Sabarimala Availability Monitor</title>
    <style>
      body{font:16px system-ui;max-width:760px;margin:40px auto;padding:0 18px;color:#18212b}
      .card{border:1px solid #d9e0e7;border-radius:14px;padding:20px}
      code{background:#f1f4f7;padding:3px 6px;border-radius:5px}
      button{padding:10px 16px;border:0;border-radius:8px;background:#175cd3;color:white}
      .muted{color:#586574;font-size:14px}
    </style></head><body>
      <h1>Sabarimala Availability Monitor</h1>
      <div class="card">
        <p><b>Target:</b> 12 December 2026 · Pamba · 3 pilgrims</p>
        <p><b>Optional contributions:</b> No / No (booking preferences only)</p>
        <p><b>Monitoring interval:</b> {{ interval }} seconds (minimum 60)</p>
        <p><b>Last check:</b> <span id="checked">Loading…</span></p>
        <p><b>Status:</b> <span id="status">Loading…</span></p>
        <p id="note" class="muted"></p>
        <p><button onclick="refreshStatus()">Refresh status</button>
        <a href="https://sabarimalaonline.org/#/login" target="_blank" rel="noopener">Open official portal</a></p>
      </div>
      <p class="muted">Monitor-only. It does not log in, reserve slots, submit pilgrim information, or confirm bookings. Verify all availability manually on the official portal.</p>
      <script>
        async function refreshStatus(){
          const r=await fetch('/api/status'); const d=await r.json();
          document.getElementById('checked').textContent=d.checked_at||'Not checked yet';
          document.getElementById('status').textContent=d.status;
          document.getElementById('note').textContent=d.note;
        }
        refreshStatus(); setInterval(refreshStatus,15000);
      </script>
    </body></html>
    """, interval=CHECK_INTERVAL)

@app.get("/api/status")
def api_status():
    return jsonify(state)

def worker():
    while True:
        check_once()
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    import threading
    threading.Thread(target=worker, daemon=True).start()
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
