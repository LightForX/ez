"""
Add sample leads for testing
"""
import os
import sys
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User, Lead

def add_sample_leads():
    """Add sample leads for testing"""
    with app.app_context():
        # Load user from Postgres: USER_EMAIL env var, or first active user
        email = os.environ.get('USER_EMAIL', '').strip().lower()
        if email:
            user = User.query.filter_by(email=email).first()
            if not user:
                print(f"[ERROR] User not found: {email}")
                print("Set USER_EMAIL to an existing user's email, or leave unset to use first user.")
                return
        else:
            user = User.query.filter_by(is_active=True).order_by(User.created_at).first()
            if not user:
                print("[ERROR] No users in database. Register first at /register")
                return
            email = user.email
            print(f"[INFO] Using first user from Postgres: {email}")
        
        print(f"[OK] Loaded user from Postgres: {email}")
        
        # Sample leads data
        sample_leads = [
            {
                'name': 'John Smith',
                'email': 'john.smith@example.com',
                'phone': '(555) 123-4567',
                'business': 'Smith & Associates',
                'message': 'Interested in your web development services. We need a new company website with e-commerce functionality.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Morning (9am-12pm)',
                'status': 'new',
                'created_at': datetime.now(timezone.utc) - timedelta(days=2)
            },
            {
                'name': 'Sarah Johnson',
                'email': 'sarah.j@techstartup.io',
                'phone': '(555) 234-5678',
                'business': 'TechStartup Inc',
                'message': 'Looking for a modern website for our SaaS product. Need landing pages, pricing, and documentation pages.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Afternoon (1pm-5pm)',
                'status': 'contacted',
                'created_at': datetime.now(timezone.utc) - timedelta(days=5)
            },
            {
                'name': 'Michael Chen',
                'email': 'mchen@restaurantgroup.com',
                'phone': '(555) 345-6789',
                'business': 'Golden Dragon Restaurant',
                'message': 'We want to create an online ordering system for our restaurant chain. Need website with menu and ordering capabilities.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Evening (5pm-8pm)',
                'status': 'new',
                'created_at': datetime.now(timezone.utc) - timedelta(hours=12)
            },
            {
                'name': 'Emily Rodriguez',
                'email': 'emily@fitnessstudio.com',
                'phone': '(555) 456-7890',
                'business': 'FitLife Studio',
                'message': 'Need a website for our fitness studio. Want to showcase classes, trainers, and allow online booking.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Morning (9am-12pm)',
                'status': 'converted',
                'created_at': datetime.now(timezone.utc) - timedelta(days=10)
            },
            {
                'name': 'David Thompson',
                'email': 'david@lawfirm.com',
                'phone': '(555) 567-8901',
                'business': 'Thompson Legal Group',
                'message': 'Professional website needed for our law firm. Must be secure and showcase our practice areas and attorney profiles.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Afternoon (1pm-5pm)',
                'status': 'contacted',
                'created_at': datetime.now(timezone.utc) - timedelta(days=1)
            },
            {
                'name': 'Lisa Anderson',
                'email': 'lisa@boutique.com',
                'phone': '(555) 678-9012',
                'business': 'Lisas Boutique',
                'message': 'E-commerce website for our fashion boutique. Need product catalog, shopping cart, and payment integration.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Morning (9am-12pm)',
                'status': 'new',
                'created_at': datetime.now(timezone.utc) - timedelta(hours=3)
            },
            {
                'name': 'Robert Williams',
                'email': 'rwilliams@consulting.com',
                'phone': '(555) 789-0123',
                'business': 'Williams Consulting',
                'message': 'Looking for a professional consulting website with case studies, services, and client testimonials.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Afternoon (1pm-5pm)',
                'status': 'archived',
                'created_at': datetime.now(timezone.utc) - timedelta(days=20)
            },
            {
                'name': 'Jennifer Martinez',
                'email': 'jennifer@photography.com',
                'phone': '(555) 890-1234',
                'business': 'Martinez Photography',
                'message': 'Portfolio website for my photography business. Need gallery, booking system, and client portal.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Evening (5pm-8pm)',
                'status': 'new',
                'created_at': datetime.now(timezone.utc) - timedelta(hours=6)
            },
            {
                'name': 'James Wilson',
                'email': 'james@realestate.com',
                'phone': '(555) 901-2345',
                'business': 'Wilson Realty',
                'message': 'Real estate website with property listings, search functionality, and virtual tour integration.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Morning (9am-12pm)',
                'status': 'contacted',
                'created_at': datetime.now(timezone.utc) - timedelta(days=3)
            },
            {
                'name': 'Amanda Brown',
                'email': 'amanda@wellness.com',
                'phone': '(555) 012-3456',
                'business': 'Wellness Center',
                'message': 'Website for our wellness center. Need appointment booking, service pages, and blog section.',
                'source': 'Contact Form',
                'page_url': '/book_call',
                'preferred_time': 'Afternoon (1pm-5pm)',
                'status': 'new',
                'created_at': datetime.now(timezone.utc) - timedelta(hours=1)
            }
        ]
        
        # Check existing leads count
        existing_count = Lead.query.filter_by(user_id=user.id).count()
        print(f"\nCurrent leads for {email}: {existing_count}")
        
        # Add sample leads
        added_count = 0
        for lead_data in sample_leads:
            # Check if lead already exists (by email and user)
            existing = Lead.query.filter_by(
                user_id=user.id,
                email=lead_data['email']
            ).first()
            
            if not existing:
                lead = Lead(
                    user_id=user.id,
                    **lead_data
                )
                db.session.add(lead)
                added_count += 1
                print(f"  + Added lead: {lead_data['name']} ({lead_data['email']})")
            else:
                print(f"  - Skipped (exists): {lead_data['name']} ({lead_data['email']})")
        
        if added_count > 0:
            db.session.commit()
            print(f"\n[OK] Added {added_count} new leads!")
        else:
            print(f"\n[INFO] All leads already exist")
        
        # Show summary
        total_leads = Lead.query.filter_by(user_id=user.id).count()
        new_leads = Lead.query.filter_by(user_id=user.id, status='new').count()
        contacted = Lead.query.filter_by(user_id=user.id, status='contacted').count()
        converted = Lead.query.filter_by(user_id=user.id, status='converted').count()
        
        print(f"\n=== Summary ===")
        print(f"Total leads: {total_leads}")
        print(f"New: {new_leads}")
        print(f"Contacted: {contacted}")
        print(f"Converted: {converted}")
        print(f"\nUser email: {email}")
        print(f"Use webhook API key (if set) to POST leads to /api/webhook/leads")

if __name__ == '__main__':
    add_sample_leads()
