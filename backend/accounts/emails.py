"""Transactional emails. Every message goes to the address the user registered with."""
import logging

from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from datetime import timedelta

from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

logger = logging.getLogger(__name__)


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    """Signed, expiring token (PASSWORD_RESET_TIMEOUT). Hashing email_verified makes each link single-use."""

    key_salt = "accounts.EmailVerificationTokenGenerator"

    def _make_hash_value(self, user, timestamp):
        return f"{user.pk}{user.email}{user.email_verified}{timestamp}"


email_verification_token = EmailVerificationTokenGenerator()


def send_email(user, subject: str, paragraphs: list[str], action: tuple[str, str] | None = None) -> bool:
    """Send a plain-text + HTML email to the user. Failures are logged, never raised,
    so a mail outage can't break registration or a completed payment."""
    context = {
        "name": user.first_name or user.display_name,
        "paragraphs": paragraphs,
        "action_label": action[0] if action else "",
        "action_url": action[1] if action else "",
    }
    message = EmailMultiAlternatives(
        subject=f"EduMind AI: {subject}",
        body=render_to_string("emails/message.txt", context),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    message.attach_alternative(render_to_string("emails/message.html", context), "text/html")
    try:
        message.send()
        return True
    except Exception:
        logger.exception("Could not send %r email to user %s", subject, user.pk)
        return False


def verification_link(user) -> str:
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    return f"{settings.FRONTEND_URL}/verify-email?uid={uid}&token={email_verification_token.make_token(user)}"


# An unverified user who signs in gets a fresh link, at most this often.
VERIFICATION_RESEND_AFTER = timedelta(minutes=30)


def send_verification_email(user) -> bool:
    sent = send_email(
        user, "Confirm your email address",
        [
            "Thanks for signing up. Please confirm this is your email address so we can send you "
            "payment receipts and course updates.",
            "The link expires in 3 days. If you didn't create an EduMind AI account, you can ignore this email.",
        ],
        ("Confirm my email", verification_link(user)),
    )
    if sent:
        user.verification_sent_at = timezone.now()
        type(user).objects.filter(pk=user.pk).update(verification_sent_at=user.verification_sent_at)
    return sent


def resend_verification_if_due(user) -> bool:
    """Send an unverified user a new confirmation link unless one went out recently."""
    if user.email_verified:
        return False
    last = user.verification_sent_at
    if last and timezone.now() - last < VERIFICATION_RESEND_AFTER:
        return False
    return send_verification_email(user)


def send_welcome_email(user) -> bool:
    if user.is_tutor:
        lines = [
            "Welcome to EduMind AI! Your email is confirmed and your tutor account is ready.",
            "Create your first course, add modules and lessons, then publish it so students can enroll.",
        ]
    else:
        lines = [
            "Welcome to EduMind AI! Your email is confirmed and your account is ready.",
            "Browse the catalog, enroll in a course and ask the AI tutor whenever you get stuck. "
            "We'll email you here to confirm every payment and enrollment.",
        ]
    return send_email(user, "Welcome aboard", lines, ("Go to my dashboard", f"{settings.FRONTEND_URL}/dashboard"))
