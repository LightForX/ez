from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone

db = SQLAlchemy()

def _iso(dt):
    """Safe datetime to ISO string for JSON; returns None if dt is None."""
    return dt.isoformat() if dt else None

class User(db.Model):
    """User model (used for webhook API key and lead ownership; no login UI)."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    business_name = db.Column(db.String(255))
    full_name = db.Column(db.String(255))
    plan = db.Column(db.String(50), default='starter', nullable=False)  # display, starter, growth, enterprise
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    last_login = db.Column(db.DateTime)
    # Custom columns (misc) shown between email and source: [{"key": "col_id", "label": "Display Name"}, ...]
    custom_columns = db.Column(db.JSON, default=lambda: [], nullable=False)
    
    # Relationship to leads
    leads = db.relationship('Lead', backref='user', lazy=True, cascade='all, delete-orphan')
    
    # After form SMS configuration
    after_form_sms_enabled = db.Column(db.Boolean, default=False)
    after_form_sms_message = db.Column(db.Text)
    
    # Google review SMS template
    google_review_message = db.Column(db.Text)
    # Webhook API key for external sites to POST leads (optional)
    webhook_api_key = db.Column(db.String(64), unique=True, index=True)
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.email}>'


class Lead(db.Model):
    """Lead model for storing form submissions"""
    __tablename__ = 'leads'
    __table_args__ = (
        # Composite index for fast count/filter by user_id + status (dashboard stats)
        db.Index('ix_leads_user_status', 'user_id', 'status'),
        # Composite index for user_id + created_at (ordering, pagination)
        db.Index('ix_leads_user_created', 'user_id', 'created_at'),
    )
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, index=True)
    phone = db.Column(db.String(50))
    business = db.Column(db.String(255))
    message = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(255))
    page_url = db.Column(db.String(500))
    preferred_time = db.Column(db.String(100))
    status = db.Column(db.String(50), default='new')  # new, contacted, converted, archived, do_not_call
    is_new = db.Column(db.Boolean, default=True, nullable=False)  # True = show "new" badge until toggled
    notes = db.Column(db.Text)
    # Misc/custom fields (keys match user's custom_columns): {"col_id": "value", ...}
    custom_fields = db.Column(db.JSON, default=lambda: {}, nullable=False)
    
    def to_dict(self):
        """Convert lead to dictionary for JSON responses"""
        return {
            'id': self.id,
            'created_at': _iso(self.created_at),
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'business': self.business,
            'message': self.message,
            'source': self.source,
            'page_url': self.page_url,
            'preferred_time': self.preferred_time,
            'status': self.status,
            'is_new': self.is_new,
            'notes': self.notes or '',
            'custom_fields': self.custom_fields if self.custom_fields is not None else {}
        }
    
    def __repr__(self):
        return f'<Lead {self.id} - {self.email}>'


class SMSTemplate(db.Model):
    """SMS template model for customizable SMS messages"""
    __tablename__ = 'sms_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    template_type = db.Column(db.String(50), default='custom')  # custom, thank_you, follow_up, etc.
    is_default = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationship to user
    user = db.relationship('User', backref='sms_templates')
    
    def to_dict(self):
        """Convert template to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'message': self.message,
            'template_type': self.template_type,
            'is_default': self.is_default,
            'created_at': _iso(self.created_at),
            'updated_at': _iso(self.updated_at)
        }
    
    def __repr__(self):
        return f'<SMSTemplate {self.id} - {self.name}>'
