"""
Database initialization script
Run this to set up the database and create an admin user
"""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app import app, db, User

def _migrate_add_columns():
    """Add new columns to existing tables (safe to run multiple times)."""
    with app.app_context():
        try:
            db.session.execute(text(
                "ALTER TABLE leads ADD COLUMN IF NOT EXISTS is_new BOOLEAN NOT NULL DEFAULT TRUE"
            ))
            db.session.execute(text(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS webhook_api_key VARCHAR(64) UNIQUE"
            ))
            db.session.commit()
            print("[OK] Migration: new columns added")
        except Exception as e:
            db.session.rollback()
            print(f"[INFO] Migration (columns may exist): {e}")

def init_database():
    """Initialize database tables and performance indexes"""
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        _migrate_add_columns()
        print("[OK] Database tables created successfully!")
        # Ensure composite indexes exist (for existing DBs - CREATE IF NOT EXISTS)
        try:
            db.session.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_leads_user_status ON leads (user_id, status)"
            ))
            db.session.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_leads_user_created ON leads (user_id, created_at)"
            ))
            db.session.commit()
            print("[OK] Performance indexes created/verified")
        except Exception as e:
            db.session.rollback()
            print(f"[INFO] Index creation (may already exist): {e}")
        
        # Optionally create admin user
        admin_email = input("\nEnter admin email (or press Enter to skip): ").strip().lower()
        if admin_email:
            if User.query.filter_by(email=admin_email).first():
                print(f"[ERROR] User {admin_email} already exists!")
                return
            
            user = User(
                email=admin_email,
                full_name="Admin User",
                business_name="Admin",
                is_active=True
            )
            db.session.add(user)
            db.session.commit()
            print(f"[OK] Admin user {admin_email} created successfully!")
            print(f"  Admin user email: {admin_email} (webhook API key can be set for lead ingestion)")

if __name__ == '__main__':
    init_database()
