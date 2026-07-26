"""
otp_service.py
---------------
Core OTP business logic: secure generation, hashing, rate limiting,
and verification. Kept independent of Flask (no request/response objects)
so it can be unit-tested in isolation.
"""

import secrets
import string
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash, check_password_hash

from database import db
from models import OTPRecord
from config import Config


def generate_otp_code() -> str:
    """
    Generate a cryptographically secure numeric OTP of length Config.OTP_LENGTH.
    Uses `secrets` (CSPRNG) instead of `random`, so values are not predictable.
    Leading zeros are allowed (e.g. '004521') to keep the space fully uniform.
    """
    return ''.join(secrets.choice(string.digits) for _ in range(Config.OTP_LENGTH))


def _get_latest_active_record(email: str):
    """Returns the most recent active (not superseded) OTP record for an email, if any."""
    return (
        OTPRecord.query
        .filter_by(email=email, is_active=True)
        .order_by(OTPRecord.created_at.desc())
        .first()
    )


def can_request_otp(email: str):
    """
    Checks whether a new OTP may be issued for this email right now.
    Enforces:
      - a cooldown between consecutive requests (anti-spam / anti-abuse)
      - a maximum number of OTP requests per rolling hour (rate limiting)

    Returns:
        (allowed: bool, reason: str)  reason is '' when allowed is True.
    """
    latest = _get_latest_active_record(email)
    if latest:
        seconds_since_last = (datetime.utcnow() - latest.created_at).total_seconds()
        if seconds_since_last < Config.RESEND_COOLDOWN_SECONDS:
            wait_seconds = int(Config.RESEND_COOLDOWN_SECONDS - seconds_since_last)
            return False, f'Please wait {wait_seconds} second(s) before requesting another OTP.'

    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    recent_request_count = (
        OTPRecord.query
        .filter(OTPRecord.email == email, OTPRecord.created_at >= one_hour_ago)
        .count()
    )
    if recent_request_count >= Config.MAX_OTP_REQUESTS_PER_HOUR:
        return False, 'Too many OTP requests for this email. Please try again later.'

    return True, ''


def create_otp(email: str) -> str:
    """
    Invalidates any previous active OTP(s) for this email, generates a new
    secure OTP, stores its salted hash with an expiry timestamp, and
    returns the PLAINTEXT otp (caller is responsible for emailing it and
    must never persist the plaintext value).
    """
    # Invalidate (supersede) any currently active OTP(s) for this email
    OTPRecord.query.filter_by(email=email, is_active=True).update({'is_active': False})

    otp_code = generate_otp_code()
    otp_hash = generate_password_hash(otp_code)
    now = datetime.utcnow()

    record = OTPRecord(
        email=email,
        otp_hash=otp_hash,
        created_at=now,
        expires_at=now + timedelta(minutes=Config.OTP_EXPIRY_MINUTES),
        is_verified=False,
        is_active=True,
        attempt_count=0,
    )
    db.session.add(record)
    db.session.commit()

    return otp_code


def verify_otp(email: str, otp_input: str):
    """
    Verifies a submitted OTP against the latest active record for the email.

    Returns:
        (status: str, message: str)
        status is one of: 'success', 'invalid', 'expired', 'not_found', 'locked'
    """
    record = _get_latest_active_record(email)

    if not record:
        return 'not_found', 'No active OTP found for this email. Please request a new OTP.'

    if record.is_verified:
        # Defensive check: a verified record is also set inactive, so this
        # branch should rarely trigger, but guards against edge cases.
        return 'invalid', 'This OTP has already been used. Please request a new OTP.'

    if datetime.utcnow() > record.expires_at:
        record.is_active = False
        db.session.commit()
        return 'expired', 'OTP has expired. Please request a new OTP.'

    if record.attempt_count >= Config.MAX_VERIFICATION_ATTEMPTS:
        record.is_active = False
        db.session.commit()
        return 'locked', 'Maximum verification attempts exceeded. Please request a new OTP.'

    if check_password_hash(record.otp_hash, otp_input):
        record.is_verified = True
        record.is_active = False
        db.session.commit()
        return 'success', 'OTP Verified Successfully'

    # Incorrect OTP: record the failed attempt
    record.attempt_count += 1
    remaining = Config.MAX_VERIFICATION_ATTEMPTS - record.attempt_count

    if remaining <= 0:
        record.is_active = False
        db.session.commit()
        return 'locked', 'Invalid OTP. Maximum attempts exceeded. Please request a new OTP.'

    db.session.commit()
    return 'invalid', f'Invalid OTP. {remaining} attempt(s) remaining.'
