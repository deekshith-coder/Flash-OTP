"""
app.py
------
Flask application entry point. Wires together config, database, and the
OTP/email services behind a small set of browser-facing routes.

Run with:
    python app.py
"""

from flask import Flask, render_template, request, redirect, url_for, flash
from email_validator import validate_email, EmailNotValidError

from config import Config
from database import db
from email_service import send_otp_email, EmailSendError
from otp_service import create_otp, verify_otp, can_request_otp


def is_valid_email(email: str) -> bool:
    """Validates email format/syntax without checking real-world deliverability."""
    if not email or len(email) > 255:
        return False
    try:
        validate_email(email, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Bind the shared SQLAlchemy instance to this app
    db.init_app(app)

    with app.app_context():
        # models must be imported so their tables are registered with db.Model
        import models  # noqa: F401
        db.create_all()

    register_routes(app)
    return app


def register_routes(app: Flask) -> None:

    @app.route('/', methods=['GET'])
    def index():
        """Email input page."""
        return render_template('index.html')

    @app.route('/generate-otp', methods=['POST'])
    def generate_otp_route():
        """Validates the email, enforces rate limits, generates + emails an OTP."""
        email = request.form.get('email', '').strip().lower()

        if not is_valid_email(email):
            flash('Please enter a valid email address.', 'danger')
            return redirect(url_for('index'))

        allowed, reason = can_request_otp(email)
        if not allowed:
            flash(reason, 'warning')
            return redirect(url_for('index'))

        try:
            otp_code = create_otp(email)
            send_otp_email(email, otp_code)
        except EmailSendError as exc:
            # Generic-enough message: doesn't leak SMTP internals to the browser
            flash(f'Could not send OTP email: {exc}', 'danger')
            return redirect(url_for('index'))
        except Exception:
            flash('An unexpected error occurred while generating the OTP. Please try again.', 'danger')
            return redirect(url_for('index'))

        flash('OTP sent successfully. Please check your inbox.', 'success')
        return redirect(url_for('verify_page', email=email))

    @app.route('/verify', methods=['GET'])
    def verify_page():
        """OTP verification page."""
        email = request.args.get('email', '')
        return render_template('verify.html', email=email)

    @app.route('/verify-otp', methods=['POST'])
    def verify_otp_route():
        """Handles OTP verification form submission."""
        email = request.form.get('email', '').strip().lower()
        otp_input = request.form.get('otp', '').strip()

        if not is_valid_email(email):
            flash('Invalid email address.', 'danger')
            return redirect(url_for('index'))

        if not otp_input.isdigit() or len(otp_input) != Config.OTP_LENGTH:
            flash(f'Please enter a valid {Config.OTP_LENGTH}-digit OTP.', 'danger')
            return redirect(url_for('verify_page', email=email))

        status, message = verify_otp(email, otp_input)

        if status == 'success':
            return render_template('success.html', email=email)

        # 'invalid', 'expired', 'not_found', 'locked' all render as an error flash
        flash(message, 'danger')
        return redirect(url_for('verify_page', email=email))

    @app.route('/resend-otp', methods=['POST'])
    def resend_otp_route():
        """Invalidates the previous OTP and issues + emails a fresh one."""
        email = request.form.get('email', '').strip().lower()

        if not is_valid_email(email):
            flash('Invalid email address.', 'danger')
            return redirect(url_for('index'))

        allowed, reason = can_request_otp(email)
        if not allowed:
            flash(reason, 'warning')
            return redirect(url_for('verify_page', email=email))

        try:
            otp_code = create_otp(email)
            send_otp_email(email, otp_code)
        except EmailSendError as exc:
            flash(f'Could not resend OTP: {exc}', 'danger')
            return redirect(url_for('verify_page', email=email))
        except Exception:
            flash('An unexpected error occurred while resending the OTP. Please try again.', 'danger')
            return redirect(url_for('verify_page', email=email))

        flash('A new OTP has been sent to your email.', 'success')
        return redirect(url_for('verify_page', email=email))


# Module-level app object (used by `flask run` and WSGI servers)
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
