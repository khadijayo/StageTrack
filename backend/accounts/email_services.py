"""Email-backed verification and password recovery helpers."""
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.contrib.auth.tokens import PasswordResetTokenGenerator

logger = logging.getLogger(__name__)


class AccountEmailTokenGenerator(PasswordResetTokenGenerator):
    def _make_hash_value(self, user, timestamp):
        return f"{super()._make_hash_value(user, timestamp)}:{user.email_verified}"


account_email_token = AccountEmailTokenGenerator()


def _send_account_email(user, subject, action, token):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    url = f"{settings.FRONTEND_URL.rstrip('/')}/{action}?uid={uid}&token={token}"
    try:
        send_mail(
            subject=subject,
            message=f"Use this link to continue: {url}\n\nIf you did not request this, you can ignore this message.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return True
    except Exception:
        logger.warning("StageTrack account email could not be sent.")
        return False


def send_verification_email(user):
    return _send_account_email(
        user,
        "Verify your StageTrack email",
        "verify-email",
        account_email_token.make_token(user),
    )


def send_password_reset_email(user):
    return _send_account_email(
        user,
        "Reset your StageTrack password",
        "reset-password",
        account_email_token.make_token(user),
    )
