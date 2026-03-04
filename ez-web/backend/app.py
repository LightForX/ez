from flask import Flask, render_template, request, jsonify, redirect, url_for, Response
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import base64
import json
import os
import urllib.request
import re
import requests
from datetime import datetime, timezone
import time
import queue
import secrets
from dotenv import load_dotenv
# Load environment variables from .env file FIRST (before importing config)
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))

try:
    from flask_caching import Cache
    cache = Cache()
    _cache_available = True
except ImportError:
    _cache_available = False
    class _NoOpCache:
        def init_app(self, app): pass
        def get(self, key): return None
        def set(self, key, value, timeout=None): pass
        def delete(self, key): pass
    cache = _NoOpCache()

from models import db, User, Lead, SMSTemplate
from config import config

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Load configuration
config_name = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[config_name])

# Initialize extensions
db.init_app(app)
if _cache_available:
    cache.init_app(app)

# CSRF Protection
csrf = CSRFProtect(app)

# Rate Limiting (set RATELIMIT_STORAGE_URI or CACHE_REDIS_URL for Redis when using multiple workers)
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri=os.environ.get('RATELIMIT_STORAGE_URI') or os.environ.get('CACHE_REDIS_URL') or 'memory://'
)

# Request size limits (10MB max)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024

@app.after_request
def add_security_headers(response):
    """Add security headers to all responses."""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    if request.is_secure:
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
    return response

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')

# Shared constants (single source of truth; security whitelists)
VALID_STATUSES = ['new', 'contacted', 'converted', 'archived', 'do_not_call']
VALID_STATUSES_FILTER = ['all'] + VALID_STATUSES

def api_err(message, code=400):
    """Standard JSON error response."""
    return jsonify({'success': False, 'message': message}), code

def api_ok(**kwargs):
    """Standard JSON success response."""
    return jsonify({'success': True, **kwargs})

def get_json_or_400():
    """Return (data, None) or (None, error_response). Safe to use: data, err = get_json_or_400(); if err: return err"""
    data = request.get_json()
    if not data:
        return None, api_err('Invalid request', 400)
    return data, None

def _invalidate_lead_stats(user_id):
    """Invalidate cached lead stats when leads change."""
    cache.delete(f'lead_stats:{user_id}')

# SSE queues for real-time lead notifications: user_id -> list of queue.Queue
_sse_queues = {}

def _send_sse_to_user(user_id, event_data):
    """Push lead event to all connected SSE clients for this user."""
    for q in _sse_queues.get(user_id, []):
        try:
            q.put_nowait(event_data)
        except Exception:
            pass

def validate_email(email):
    """Validate email format"""
    if not email or len(email) > 255:
        return False
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, email))

def sanitize_input(text, max_length=500):
    """Sanitize user input"""
    if not text:
        return ''
    # Remove null bytes and control characters
    text = ''.join(c for c in str(text) if c.isprintable() or c.isspace())
    # Limit length
    return text.strip()[:max_length]

@app.route('/api/webhook/leads', methods=['POST'])
@limiter.limit("30 per minute")
@csrf.exempt
def webhook_leads():
    """Public endpoint for external sites to POST leads. Requires X-API-Key or api_key in JSON."""
    try:
        data = request.get_json(silent=True) or request.form.to_dict() or {}
        api_key = request.headers.get('X-API-Key') or data.get('api_key', '').strip()
        if not api_key:
            return jsonify({'success': False, 'message': 'api_key or X-API-Key required'}), 401
        user = User.query.filter_by(webhook_api_key=api_key, is_active=True).first()
        if not user:
            return jsonify({'success': False, 'message': 'Invalid API key'}), 401
        name = sanitize_input(data.get('name', '').strip(), max_length=255) or 'Anonymous'
        email = (data.get('email', '') or '').strip().lower()
        message = sanitize_input(data.get('message', '').strip(), max_length=5000)
        if not email or not message:
            return jsonify({'success': False, 'message': 'Email and message are required'}), 400
        if not validate_email(email):
            return jsonify({'success': False, 'message': 'Invalid email format'}), 400
        phone = sanitize_input(data.get('phone', '').strip(), max_length=50) or None
        business = sanitize_input(data.get('business', '').strip(), max_length=255) or None
        source = sanitize_input(data.get('source', '').strip(), max_length=255) or 'webhook'
        page_url = sanitize_input(data.get('page_url', '').strip(), max_length=500) or None
        preferred_time = sanitize_input(data.get('preferred_time', '').strip(), max_length=100) or None
        if phone and not re.match(r'^[\d\s\-\+\(\)]+$', phone):
            phone = None
        lead = Lead(
            user_id=user.id,
            name=name,
            email=email,
            phone=phone,
            business=business,
            message=message,
            source=source,
            page_url=page_url,
            preferred_time=preferred_time,
            status='new',
            is_new=True
        )
        db.session.add(lead)
        db.session.commit()
        _invalidate_lead_stats(user.id)
        _send_sse_to_user(user.id, {'type': 'new_lead', 'lead': lead.to_dict()})
        discord_ok = _post_discord_webhook(lead.to_dict())
        if not discord_ok:
            return api_err('Could not deliver notification. Please try again.', 500)
        if lead.phone and getattr(user, "after_form_sms_enabled", False):
            template = (user.after_form_sms_message or DEFAULT_AFTER_FORM_SMS).strip()
            if template:
                user_name = (user.full_name or user.business_name or user.email or "We").strip()
                body = template.format(
                    name=lead.name or "there",
                    user_name=user_name,
                    message=(lead.message or "")[:200],
                )
                _send_twilio_sms(lead.phone, body)
        return api_ok(message='Lead received', lead=lead.to_dict())
    except Exception as e:
        db.session.rollback()
        return api_err(f'Failed to create lead: {str(e)}', 500)

# ========== PUBLIC ROUTES ==========

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/pricing')
def pricing():
    return render_template('pricing.html')

@app.route('/seo')
def seo():
    return render_template('seo.html')

@app.route('/automations')
def automations():
    """Automations & workflows upsell page."""
    return render_template('automations.html')

@app.route('/contact')
def contact():
    """Redirect to Book a Call (contact page removed)."""
    return redirect(url_for('book_call'), code=302)

@app.route('/book-call')
def book_call():
    return render_template('book_call.html')

@app.route('/crm-integration')
def crm_integration():
    """CRM integration page with supported CRMs and logos."""
    return render_template('crm_integration.html')

@app.route('/dashboard-features')
def dashboard_features():
    """Redirect legacy dashboard-features URL to CRM integration."""
    return redirect(url_for('crm_integration'), code=302)

@app.route('/review')
def review():
    return redirect('/google-review', code=302)

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/sitemap.xml')
def sitemap():
    """Sitemap.xml for all public pages — technical SEO foundation."""
    base = request.url_root.rstrip('/')
    # Public pages only (no login, dashboard, or user-specific)
    paths = [
        '/',
        '/services',
        '/pricing',
        '/seo',
        '/automations',
        '/book-call',
        '/crm-integration',
        '/privacy',
        '/google-review',
        '/google-ads',
        '/examples',
    ]
    urls = '\n'.join(
        f'  <url><loc>{base}{p if p != "/" else ""}</loc><changefreq>weekly</changefreq><priority>0.9</priority></url>'
        for p in paths
    )
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>'''
    return Response(xml, mimetype='application/xml')

@app.route('/robots.txt')
def robots():
    """Robots.txt configuration — technical SEO foundation."""
    base = request.url_root.rstrip('/')
    sitemap_url = f'{base}/sitemap.xml'
    text = f'''User-agent: *
Allow: /
Disallow: /api/

Sitemap: {sitemap_url}
'''
    return Response(text, mimetype='text/plain')

@app.route('/google-review')
def google_review():
    google_url = (
        request.args.get('google_url')
        or os.getenv('GOOGLE_REVIEW_URL')
        or 'https://www.google.com/maps/search/?api=1&query=google+reviews'
    )
    return render_template('google_review.html', google_url=google_url)

@app.route('/google-ads')
def google_ads():
    """Google Ads resources and how ez-web sites are built to convert for paid traffic."""
    return render_template('google_ads.html')

def _get_static_dir():
    """Resolve static directory: project root + 'static' (works regardless of Flask root_path)."""
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.abspath(os.path.join(project_root, 'static'))


@app.route('/download/website-guide.pdf')
def download_website_guide():
    """Serve the PDF guide from static file, or generate if missing. Forces download."""
    static_dir = _get_static_dir()
    static_pdf_path = os.path.join(static_dir, 'ez-web-website-guide.pdf')
    try:
        if os.path.isfile(static_pdf_path):
            with open(static_pdf_path, 'rb') as f:
                pdf_bytes = f.read()
        else:
            pdf_bytes = build_guide_pdf(static_dir)
            try:
                with open(static_pdf_path, 'wb') as f:
                    f.write(pdf_bytes)
            except Exception:
                pass
        response = Response(pdf_bytes, mimetype='application/pdf')
        response.headers['Content-Disposition'] = 'attachment; filename="ez-web-website-guide.pdf"'
        response.headers['Content-Length'] = str(len(pdf_bytes))
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        return response
    except Exception as e:
        app.logger.exception('PDF guide failed: %s', e)
        return Response('Guide temporarily unavailable.', status=503, mimetype='text/plain')

# ========== EXAMPLE SITES ==========

@app.route('/examples')
def examples():
    return render_template('examples.html')

# ========== EMAIL & LEAD PROCESSING ==========

def _post_webhook(url: str, payload: dict) -> None:
    """Post to webhook URL"""
    req = urllib.request.Request(
        url=url,
        method="POST",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        resp.read()


def _post_discord_webhook(lead: dict, max_retries: int = 4) -> bool:
    """Send lead to Discord webhook. Waits for success, retries on failure. Returns True only when Discord confirms."""
    url = (os.getenv("DISCORD_WEBHOOK_URL") or "").strip()
    if not url:
        print("[discord] DISCORD_WEBHOOK_URL not set, skipping")
        return True  # no Discord configured = don't fail the request
    msg = (lead.get("message") or "")[:1000]
    payload = {
        "username": "ez-web Leads",
        "embeds": [{
            "title": "New Lead",
            "color": 3447003,
            "fields": [
                {"name": "Name", "value": str(lead.get("name") or "—")[:1024], "inline": True},
                {"name": "Email", "value": str(lead.get("email") or "—")[:1024], "inline": True},
                {"name": "Phone", "value": str(lead.get("phone") or "—")[:1024], "inline": True},
                {"name": "Business", "value": str(lead.get("business") or "—")[:1024], "inline": True},
                {"name": "Source", "value": str(lead.get("source") or "—")[:1024], "inline": True},
                {"name": "Page", "value": str(lead.get("page_url") or "—")[:1024], "inline": True},
                {"name": "Preferred Time", "value": str(lead.get("preferred_time") or "—")[:1024], "inline": False},
                {"name": "Message", "value": msg or "—", "inline": False},
                {"name": "Time", "value": str(lead.get("created_at") or "—")[:1024], "inline": False},
            ],
        }],
    }
    for attempt in range(max_retries):
        try:
            r = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=15)
            if r.status_code in (200, 204):
                print(f"[discord] lead sent successfully (attempt {attempt + 1})")
                return True
            print(f"[discord] attempt {attempt + 1}/{max_retries} failed: {r.status_code} {r.text[:200]}")
        except Exception as e:
            print(f"[discord] attempt {attempt + 1}/{max_retries} error: {e}")
        if attempt < max_retries - 1:
            delay = 2 ** attempt
            time.sleep(delay)
    print("[discord] all retries failed")
    return False


def _normalize_phone_for_twilio(phone):
    """Strip to digits; if 10 digits assume US and prepend +1. Return None if too short."""
    if not phone or not isinstance(phone, str):
        return None
    digits = re.sub(r"\D", "", phone.strip())
    if len(digits) == 10:
        return "+1" + digits
    if len(digits) == 11 and digits.startswith("1"):
        return "+" + digits
    if digits.startswith("1") or (len(digits) >= 10 and len(digits) <= 15):
        return "+" + digits
    return None


def _send_twilio_sms(to_number: str, body: str) -> bool:
    """
    Send one SMS via Twilio REST API using requests only.
    Requires env: TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER.
    Returns True if Twilio accepted the message (201), False otherwise.
    """
    account_sid = (os.getenv("TWILIO_ACCOUNT_SID") or "").strip()
    auth_token = (os.getenv("TWILIO_AUTH_TOKEN") or "").strip()
    from_number = (os.getenv("TWILIO_FROM_NUMBER") or "").strip()
    if not account_sid or not auth_token or not from_number:
        print("[twilio] TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, or TWILIO_FROM_NUMBER not set, skipping SMS")
        return False
    to_number = _normalize_phone_for_twilio(to_number)
    if not to_number:
        print("[twilio] could not normalize phone number for SMS")
        return False
    url = f"https://api.twilio.com/2010-04-01/Accounts/{account_sid}/Messages.json"
    auth = base64.b64encode(f"{account_sid}:{auth_token}".encode()).decode()
    headers = {
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {
        "To": to_number,
        "From": from_number,
        "Body": (body or "")[:1600],
    }
    try:
        r = requests.post(url, headers=headers, data=data, timeout=15)
        if r.status_code in (200, 201):
            print("[twilio] SMS sent successfully to", to_number)
            return True
        print("[twilio] SMS failed:", r.status_code, r.text[:300])
        return False
    except Exception as e:
        print("[twilio] SMS error:", e)
        return False


@app.route('/api/contact', methods=['POST'])
@limiter.limit("10 per minute")  # Rate limit form submissions
@csrf.exempt  # Public API endpoint
def contact_api():
    """Handle contact form submissions with input validation"""
    try:
        data = request.get_json(silent=True) or {}
        
        # Validate required fields
        email = (data.get('email') or '').strip().lower()
        message = (data.get('message') or '').strip()
        
        if not email or not message:
            return jsonify({
                'success': False,
                'message': 'Email and message are required.'
            }), 400
        
        # Validate email format
        if not validate_email(email):
            return jsonify({
                'success': False,
                'message': 'Invalid email format.'
            }), 400
        
        # Sanitize and validate inputs
        name = sanitize_input(data.get("name") or "Anonymous", max_length=255)
        phone = sanitize_input(data.get("phone") or "", max_length=50)
        business = sanitize_input(data.get("business") or "", max_length=255) or None
        message = sanitize_input(message, max_length=5000)  # Limit message length
        source = sanitize_input(data.get("source") or request.path, max_length=255) or None
        page_url = sanitize_input(data.get("page_url") or request.referrer or "", max_length=500) or None
        preferred_time = sanitize_input(data.get("preferred_time") or "", max_length=100) or None
        
        # Validate phone format if provided
        if phone and not re.match(r'^[\d\s\-\+\(\)]+$', phone):
            phone = None  # Invalid phone format, set to None
        
        # Associate lead with user - auto-create user if needed
        # Use the owner email from form data, environment, or use the form submitter's email domain
        owner_email = data.get('owner_email')
        
        # If no owner_email in form, try to get from environment
        if not owner_email:
            owner_email = os.getenv('LEAD_NOTIFY_EMAIL') or os.getenv('SMTP_FROM')
        
        # If still no owner email, extract domain from lead email and create user
        if not owner_email:
            if email and '@' in email:
                # Use a default pattern: admin@domain.com
                domain = email.split('@')[1]
                owner_email = f'admin@{domain}'
            else:
                owner_email = 'admin@example.com'
        
        owner_email = owner_email.strip().lower()
        
        # Validate owner email
        if not validate_email(owner_email):
            owner_email = 'admin@example.com'
        
        # Find or create user
        user = User.query.filter_by(email=owner_email).first()
        if not user:
            user = User(
                email=owner_email,
                is_active=True
            )
            # Set a default password for new users (they'll need to reset it)
            user.set_password('changeme123')
            # Set default after-form SMS configuration (required)
            user.after_form_sms_enabled = True
            user.after_form_sms_message = "Hi {name}, thank you for your inquiry! We've received your message and will get back to you soon. - {user_name}"
            db.session.add(user)
            db.session.commit()
        else:
            # Ensure existing users have default SMS message if not set
            if not user.after_form_sms_message:
                user.after_form_sms_enabled = True
                user.after_form_sms_message = DEFAULT_AFTER_FORM_SMS
                db.session.commit()

        lead_data = {
            "created_at": datetime.now(timezone.utc),
            "name": name,
            "email": email,
            "phone": phone,
            "business": business,
            "message": message,
            "source": source,
            "page_url": page_url,
            "preferred_time": preferred_time,
        }

        # Save to PostgreSQL
        lead = Lead(
            user_id=user.id,
            **lead_data
        )
        db.session.add(lead)
        db.session.commit()
        _invalidate_lead_stats(user.id)
        _send_sse_to_user(user.id, {'type': 'new_lead', 'lead': lead.to_dict()})
        # Refresh user to get latest SMS configuration
        db.session.refresh(user)

        # Discord webhook — wait for success, retry on failure. Fail request if Discord never confirms.
        discord_ok = _post_discord_webhook(lead.to_dict())
        if not discord_ok:
            return jsonify({
                'success': False,
                'message': 'We saved your message but could not deliver the notification. Please try again.'
            }), 500

        # Optional custom webhook
        webhook_url = os.getenv("LEAD_WEBHOOK_URL")
        if webhook_url:
            try:
                _post_webhook(webhook_url, {"event": "lead.created", "lead": lead.to_dict()})
            except Exception as hook_err:
                print(f"[lead] webhook failed: {hook_err}")

        # Optional Twilio SMS to lead (template from user.after_form_sms_message)
        if lead.phone and getattr(user, "after_form_sms_enabled", False):
            template = (user.after_form_sms_message or DEFAULT_AFTER_FORM_SMS).strip()
            if template:
                user_name = (user.full_name or user.business_name or user.email or "We").strip()
                body = template.format(
                    name=lead.name or "there",
                    user_name=user_name,
                    message=(lead.message or "")[:200],
                )
                _send_twilio_sms(lead.phone, body)

        return jsonify({
            'success': True,
            'message': 'Thank you for your message! We will get back to you soon.'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Error processing request: {str(e)}'
        }), 500

# ========== DATABASE INITIALIZATION ==========

@app.cli.command('init-db')
def init_db():
    """Initialize database tables"""
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    port = int(os.getenv('PORT', 5000))
    print(f"Starting server on http://localhost:{port}")
    app.run(debug=True, host='0.0.0.0', port=port)
