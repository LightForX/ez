import os
from datetime import timedelta

class Config:
    """Base configuration"""
    # SECRET_KEY must be set in production via environment variable
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        import secrets
        SECRET_KEY = secrets.token_urlsafe(32)  # Generate a secure random key if not set
        if os.environ.get('FLASK_ENV') == 'production':
            raise ValueError('SECRET_KEY must be set in production environment!')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # SQLite: no external DB server; file stored in project instance folder
    _base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    _instance_dir = os.path.join(_base_dir, 'instance')
    os.makedirs(_instance_dir, exist_ok=True)
    _sqlite_path = os.path.join(_instance_dir, 'ezweb.db').replace('\\', '/')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f'sqlite:///{_sqlite_path}'
    SQLALCHEMY_ENGINE_OPTIONS = {}

    # Cache: 'simple' (in-memory), or 'redis' (set CACHE_REDIS_URL for Redis)
    CACHE_TYPE = os.environ.get('CACHE_TYPE', 'simple')
    CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes
    _redis_url = os.environ.get('CACHE_REDIS_URL')
    if _redis_url:
        CACHE_TYPE = 'redis'
        CACHE_REDIS_URL = _redis_url
    
    # Session configuration - Long-lasting sessions (1 year)
    PERMANENT_SESSION_LIFETIME = timedelta(days=365)
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_MAX_AGE = 31536000  # 1 year in seconds
    SESSION_COOKIE_DOMAIN = os.environ.get('SESSION_COOKIE_DOMAIN')  # e.g. .ez-web.com for app.ez-web.com

    # Dashboard app subdomain - separate safe instance (app.ez-web.com)
    APP_HOST = os.environ.get('APP_HOST', 'app.ez-web.com')  # used in production for redirects
    PREFERRED_URL_SCHEME = os.environ.get('PREFERRED_URL_SCHEME', 'https')  # https in production
    
class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration - dashboard served at APP_HOST (app.ez-web.com)"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_DOMAIN = os.environ.get('SESSION_COOKIE_DOMAIN', '.ez-web.com')
    PREFERRED_URL_SCHEME = 'https'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
