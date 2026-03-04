# Twilio SMS integration (requests only)

ez-web can send an SMS to the lead when someone submits a form (contact or book-a-call), using Twilio’s REST API and only the `requests` library — no Twilio SDK.

## 1. Twilio setup

1. Sign up at [twilio.com](https://www.twilio.com) and get:
   - **Account SID**
   - **Auth Token**
   - A **Twilio phone number** (e.g. “From” number for sending SMS)

2. (Recommended) Complete Twilio’s A2P campaign registration so your “From” number can send to US/other regions without filtering.

## 2. Environment variables

Add to your `.env` (do not commit real values to git):

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_FROM_NUMBER=+15551234567
```

- **TWILIO_ACCOUNT_SID** — from Twilio Console → Account → API keys & tokens.
- **TWILIO_AUTH_TOKEN** — same place; keep it secret.
- **TWILIO_FROM_NUMBER** — your Twilio phone number in E.164 (e.g. `+15551234567`).

If any of these are missing, the app will not send SMS and will log `[twilio] ... not set, skipping SMS`.

## 3. How it works in code

SMS is sent with a single HTTP POST; no Twilio SDK is used.

### Request

- **URL:** `https://api.twilio.com/2010-04-01/Accounts/{AccountSid}/Messages.json`
- **Method:** POST
- **Auth:** HTTP Basic: `Base64(AccountSid + ":" + AuthToken)`
- **Content-Type:** `application/x-www-form-urlencoded`
- **Body:**
  - `To` — lead’s phone in E.164 (e.g. `+15559876543`)
  - `From` — your Twilio number (e.g. `TWILIO_FROM_NUMBER`)
  - `Body` — message text (max 1600 chars; long messages become multi-part)

### Example with `requests`

```python
import base64
import os
import requests

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
from_number = os.getenv("TWILIO_FROM_NUMBER")

url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
auth = base64.b64encode(f"{account_sid}:{auth_token}".encode()).decode()
headers = {
    "Authorization": f"Basic {auth}",
    "Content-Type": "application/x-www-form-urlencoded",
}
data = {
    "To": "+15559876543",
    "From": from_number,
    "Body": "Hi Jane, we got your request. We'll reach out within 24 hours.",
}

r = requests.post(url, headers=headers, data=data, timeout=15)
# 200 or 201 = success
```

### When the app sends SMS

- **Contact form (`/api/contact`):** After the lead is saved and Discord (if configured) succeeds, if the lead has a **phone** and the owning **user** has `after_form_sms_enabled = True`, the app builds the message from the user’s **after_form_sms_message** template and calls Twilio.
- **Webhook leads (`/api/webhook/leads`):** Same: if the lead has a phone and the user has `after_form_sms_enabled`, the app sends one SMS using that user’s template.

SMS is best-effort: if Twilio fails, the API still returns success (lead is saved); errors are logged.

### Phone normalization

- Digits only are taken from the submitted phone.
- 10 digits → treated as US and prefixed with `+1`.
- 11 digits starting with `1` → prefixed with `+`.
- Otherwise the number is prefixed with `+` if it looks long enough (10–15 digits). Invalid or too-short numbers are skipped and no SMS is sent.

### Message template

Stored in `User.after_form_sms_message`. Placeholders:

- `{name}` — lead’s name (or “there” if missing)
- `{user_name}` — your full name, business name, or email
- `{message}` — lead’s message (first 200 chars)

Example template:

```text
Hi {name}, thank you for your inquiry! We've received your message and will get back to you soon. - {user_name}
```

Default (used when none is set) is the same as above.

## 4. Enabling SMS per user

- **Database:** Set `after_form_sms_enabled = True` and optionally `after_form_sms_message` for the `User` that owns the leads (e.g. the one tied to `LEAD_NOTIFY_EMAIL` or the webhook API key).
- **Admin tool:** If you have an admin UI for user/SMS settings, use it to turn on “after form SMS” and edit the template.

## 5. Testing

1. Set `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER` in `.env`.
2. Ensure the user that will own the test lead has `after_form_sms_enabled = True` (and optionally a custom `after_form_sms_message`).
3. Submit a contact form or a webhook lead that includes a valid **phone** number.
4. Check logs for `[twilio] SMS sent successfully to +1...` or any `[twilio]` error.
5. In Twilio Console → Monitor → Logs → Messaging, confirm the message and status.

## 6. Troubleshooting

- **No SMS sent:** Confirm all three env vars are set, lead has a phone, and the owning user has `after_form_sms_enabled = True`. Check logs for `[twilio] could not normalize phone number` or `not set, skipping SMS`.
- **Twilio 4xx/5xx:** Check Account SID and Auth Token, that the “From” number is a valid Twilio number capable of SMS, and that the “To” number is in E.164. See Twilio’s error message in the response body (logged in app).
- **Carrier filtering / A2P:** Register an A2P campaign (see `TWILIO_A2P_CAMPAIGN_FILL_OUT.md`) and use compliant messaging (e.g. confirmation/follow-up only, no marketing).
