# ez-web

Simple website onboarding: lead capture, forms, and optional SMS automations.

## Features

- Fast, SEO-optimized marketing sites
- Lead capture forms (contact, book-a-call)
- Optional SMS (Twilio) for confirmations and follow-ups
- CRM/Spreadsheet integration (HubSpot, Google Sheets)
- Optional automations: missed-call text-back, review follow-ups

## Tech

- **Backend**: Flask, SQLAlchemy (SQLite by default)
- **Frontend**: HTML/CSS/JavaScript, Jinja2 templates
- **SMS**: Twilio (optional; see `TWILIO_SMS_SETUP.md` if needed)

## Run locally

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Server runs at http://localhost:5000. The SQLite database is created automatically in `instance/ezweb.db` if it doesn’t exist.

## Optional: `.env`

Create a `.env` in the project root if you need to override defaults (e.g. Twilio, SMTP). See `TWILIO_SMS_SETUP.md` for SMS. Do not commit `.env` or put real secrets in it.
