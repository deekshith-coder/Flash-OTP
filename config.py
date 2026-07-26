"""
config.py
---------
Centralized application configuration.
All secrets/credentials are read from environment variables (via .env),
never hardcoded in source code.
"""

import os
from dotenv import load_dotenv

# Load variables from a local .env file (if present) into the process environment
load_dotenv()


class Config:
    # Flask secret key - required for session/flash messages. MUST be overridden in production.
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    # Database configuration (SQLite by default, override via DATABASE_URL)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///otp_database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # SMTP / email configuration - no defaults for credentials (must be supplied by user)
    SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', '587'))
    SMTP_EMAIL = os.environ.get('SMTP_EMAIL')          # sender email address
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD')    # Gmail App Password (NOT the account password)

    # OTP behaviour configuration
    OTP_LENGTH = int(os.environ.get('OTP_LENGTH', '6'))
    OTP_EXPIRY_MINUTES = int(os.environ.get('OTP_EXPIRY_MINUTES', '5'))
    MAX_VERIFICATION_ATTEMPTS = int(os.environ.get('MAX_VERIFICATION_ATTEMPTS', '3'))
    RESEND_COOLDOWN_SECONDS = int(os.environ.get('RESEND_COOLDOWN_SECONDS', '60'))
    MAX_OTP_REQUESTS_PER_HOUR = int(os.environ.get('MAX_OTP_REQUESTS_PER_HOUR', '5'))
