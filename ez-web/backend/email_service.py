"""
Email Service - SMTP only
"""
import os
import smtplib
from email.message import EmailMessage
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()


class EmailService:
    """Email service via SMTP."""

    def __init__(self):
        self.smtp_host = os.getenv('SMTP_HOST', '')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_username = os.getenv('SMTP_USERNAME', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.smtp_from = os.getenv('SMTP_FROM') or self.smtp_username
        self.smtp_use_tls = (os.getenv('SMTP_USE_TLS', 'true').lower() == 'true')

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        from_email: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Send email via SMTP."""
        from_email = from_email or self.smtp_from

        if not self.smtp_host or not from_email:
            return {
                'success': False,
                'message': 'SMTP not configured',
                'method': 'smtp'
            }

        try:
            msg = EmailMessage()
            msg['From'] = from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.set_content(body)

            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=15) as server:
                if self.smtp_use_tls:
                    server.starttls()
                if self.smtp_username and self.smtp_password:
                    server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)

            return {
                'success': True,
                'message': 'Email sent via SMTP',
                'method': 'smtp'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'SMTP error: {str(e)}',
                'method': 'smtp'
            }

    def test_connection(self) -> Dict[str, Any]:
        """Test SMTP connection."""
        if not self.smtp_host:
            return {
                'success': False,
                'message': 'SMTP not configured',
                'method': 'smtp'
            }

        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10) as server:
                if self.smtp_use_tls:
                    server.starttls()
                if self.smtp_username and self.smtp_password:
                    server.login(self.smtp_username, self.smtp_password)

            return {
                'success': True,
                'message': 'SMTP connection successful',
                'method': 'smtp'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'SMTP test failed: {str(e)}',
                'method': 'smtp'
            }


_email_service = EmailService()


def send_email(to_email: str, subject: str, body: str, **kwargs) -> Dict[str, Any]:
    """Send email using the configured SMTP service."""
    return _email_service.send_email(to_email, subject, body, **kwargs)


def get_email_service() -> EmailService:
    """Get the email service instance."""
    return _email_service
