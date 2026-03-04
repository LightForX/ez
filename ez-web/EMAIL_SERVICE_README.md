# Email Service

## Overview

Email is sent via SMTP only.

## Configuration

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=your-email@gmail.com
SMTP_USE_TLS=true
```

## Files

- `backend/email_service.py` - SMTP email service
