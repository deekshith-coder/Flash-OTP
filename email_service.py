"""
email_service.py
-----------------
Handles composing and sending the OTP verification email via SMTP
(configured for Gmail by default, but works with any standard SMTP provider).

Credentials are read from Config (which reads them from environment
variables) - nothing is hardcoded here.
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from config import Config


class EmailSendError(Exception):
    """Raised when the OTP email could not be sent."""
    pass


def _build_message(recipient_email: str, otp_code: str) -> MIMEMultipart:
    """Builds a professional multipart (plain + HTML) email message."""
    subject = 'Email Verification OTP'

    plain_body = (
        f'Your OTP is {otp_code}.\n'
        f'This OTP expires in {Config.OTP_EXPIRY_MINUTES} minutes.\n\n'
        'If you did not request this code, please ignore this email.'
    )

    html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif; background-color:#f4f4f7; padding:24px;">
        <div style="max-width:480px;margin:auto;background:#ffffff;border-radius:10px;
                    padding:32px;border:1px solid #e5e5ea;">
          <h2 style="color:#2c3e50;margin-top:0;">Email Verification</h2>
          <p style="color:#444;">Use the code below to verify your email address:</p>
          <p style="font-size:32px;font-weight:bold;letter-spacing:6px;
                    color:#5a4fcf;text-align:center;margin:24px 0;">{otp_code}</p>
          <p style="color:#444;">This OTP expires in
             <strong>{Config.OTP_EXPIRY_MINUTES} minutes</strong>.</p>
          <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
          <p style="font-size:12px;color:#999;">
            If you did not request this code, you can safely ignore this email.
          </p>
        </div>
      </body>
    </html>
    """

    message = MIMEMultipart('alternative')
    message['Subject'] = subject
    message['From'] = Config.SMTP_EMAIL
    message['To'] = recipient_email

    # Attach plain text first, HTML second (clients prefer the last part that they can render)
    message.attach(MIMEText(plain_body, 'plain'))
    message.attach(MIMEText(html_body, 'html'))

    return message


def send_otp_email(recipient_email: str, otp_code: str) -> None:
    """
    Sends the OTP email using SMTP over STARTTLS.
    Raises EmailSendError on any failure (auth, connection, etc.)
    so callers can show a safe, generic message to the user.
    """
    if not Config.SMTP_EMAIL or not Config.SMTP_PASSWORD:
        raise EmailSendError(
            'SMTP credentials are not configured. Set SMTP_EMAIL and SMTP_PASSWORD environment variables.'
        )

    message = _build_message(recipient_email, otp_code)

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT, timeout=15) as server:
            server.starttls(context=context)
            server.login(Config.SMTP_EMAIL, Config.SMTP_PASSWORD)
            server.sendmail(Config.SMTP_EMAIL, recipient_email, message.as_string())
    except smtplib.SMTPAuthenticationError:
        raise EmailSendError('SMTP authentication failed. Please check SMTP_EMAIL/SMTP_PASSWORD.')
    except smtplib.SMTPConnectError:
        raise EmailSendError('Could not connect to the SMTP server. Check SMTP_SERVER/SMTP_PORT.')
    except smtplib.SMTPException as exc:
        raise EmailSendError(f'Failed to send email: {exc}')
    except OSError as exc:
        # Covers network/timeout errors raised by the socket layer
        raise EmailSendError(f'Network error while sending email: {exc}')
