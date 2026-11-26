# Cloud-hosted Sabarimala Availability Monitor

This starter is a **monitor-only** cloud dashboard. It is deliberately not an unattended booking bot.

## Included configuration
- Intended visit date: 12 December 2026
- Route preference: Pamba
- Pilgrim count: 3
- Contribution preferences: No / No

These are displayed as planning notes only; the monitor does not enter them into the portal.

## Deploy on Render
1. Create a GitHub repository and upload `app.py`, `requirements.txt`, and `render.yaml`.
2. Sign in to Render and choose **New → Blueprint**.
3. Connect the repository and deploy the Blueprint.
4. Open the generated HTTPS service URL to view the dashboard.

## Run locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open `http://localhost:8080`.

## Configuration
Set `CHECK_INTERVAL_SECONDS` to 300 or higher. The app enforces a 60-second minimum, but 300 seconds (5 minutes) is the default. Only use automated checks if permitted by the official portal's current terms.

## Important limitations
- The public page may be a JavaScript single-page app. A plain HTTP text check may not see calendar availability and can show `no_text_indicator` even when slots exist.
- Do not add login credentials, OTP, CAPTCHA bypass, private API scraping, slot holding, automatic submission, payment or final booking confirmation.
- Complete the booking yourself through the official portal, verify all three pilgrim records and preferences, and download the confirmed ticket manually.
- Do not commit passwords, OTPs, identity documents or other personal data to GitHub or cloud environment variables.
