"""
models.py
---------
SQLAlchemy ORM models for the Email OTP application.
"""

from datetime import datetime
from database import db


class OTPRecord(db.Model):
    """
    Stores a single OTP issuance for an email address.

    A new row is created every time an OTP is generated (initial request
    or resend). Older rows for the same email are marked inactive
    (is_active = False) so only the most recent OTP is ever valid.
    """
    __tablename__ = 'otp_records'

    id = db.Column(db.Integer, primary_key=True)

    # The email address the OTP was issued to
    email = db.Column(db.String(255), nullable=False, index=True)

    # Never store the plaintext OTP - only a salted hash
    otp_hash = db.Column(db.String(255), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)

    # Has this OTP already been successfully used to verify the email?
    is_verified = db.Column(db.Boolean, default=False, nullable=False)

    # Is this the currently "live" OTP for the email? Set False when:
    #   - a newer OTP is generated (superseded)
    #   - it expires
    #   - it gets used
    #   - max verification attempts are exceeded
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    # Number of failed verification attempts made against this record
    attempt_count = db.Column(db.Integer, default=0, nullable=False)

    def __repr__(self):
        return f'<OTPRecord id={self.id} email={self.email} verified={self.is_verified} active={self.is_active}>'
