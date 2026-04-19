
import os


class Config:
    SECRET_KEY = "Myworkisawesome"
    SQLALCHEMY_DATABASE_URI = "sqlite:///mad.db"

    SECURITY_PASSWORD_SALT = "myworkisawesome"

    SECURITY_TOKEN_AUTHENTICATION_HEADER = "Authentication-Token"
    SECURITY_TOKEN_AUTHENTICATION_KEY = "auth_token"

    SECURITY_API_ENABLED_METHODS = ["token"]
    SECURITY_REDIRECT_BEHAVIOR = "spa"
    SECURITY_UNAUTHORIZED_VIEW = None

    WTF_CSRF_ENABLED = False
    SECURITY_CSRF_PROTECT = False

    broker_url = 'redis://localhost:6379/0'
    result_backend = 'redis://localhost:6379/0'
    timezone = 'Asia/Kolkata'
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = "redis://localhost:6379/2"
    CACHE_DEFAULT_TIMEOUT = 300

    # Mail / notifications (used by Celery tasks)
    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
    SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true")
    MAIL_FROM = os.getenv("MAIL_FROM", SMTP_USERNAME or "noreply@placement-portal.local")
    GOOGLE_CHAT_WEBHOOK_URL = os.getenv("GOOGLE_CHAT_WEBHOOK_URL")
