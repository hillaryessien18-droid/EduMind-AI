from django.conf import settings
from django.db import transaction
from django.utils import timezone

from accounts.emails import send_email
from courses.models import Enrollment

from .models import Payment


def has_paid(student, course) -> bool:
    return Payment.objects.filter(student=student, course=course, status=Payment.Status.SUCCESSFUL).exists()


def mark_successful(payment, provider_reference: str = "", reviewer=None) -> Payment:
    """Record the payment, enroll the student and email the confirmation, exactly once
    even if the browser return, a webhook and an admin approval race each other."""
    with transaction.atomic():
        # Lock only the payment row: PostgreSQL rejects FOR UPDATE across the nullable course join.
        payment = Payment.objects.select_for_update(of=("self",)).select_related("student", "course").get(pk=payment.pk)
        if payment.status == Payment.Status.SUCCESSFUL:
            return payment
        payment.status = Payment.Status.SUCCESSFUL
        payment.paid_at = timezone.now()
        payment.provider_reference = provider_reference or payment.provider_reference
        payment.reviewed_by = reviewer
        payment.save()
        if payment.course:
            Enrollment.objects.get_or_create(student=payment.student, course=payment.course)
    send_payment_confirmed_email(payment)
    return payment


def mark_failed(payment, note: str = "", reviewer=None) -> Payment:
    if payment.status == Payment.Status.SUCCESSFUL:
        return payment
    was_reviewed = payment.status == Payment.Status.AWAITING_REVIEW
    payment.status = Payment.Status.FAILED
    payment.review_note = note[:255]
    payment.reviewed_by = reviewer
    payment.save()
    if was_reviewed:
        send_bank_transfer_rejected_email(payment)
    return payment


def course_link(course) -> str:
    return f"{settings.FRONTEND_URL}/courses/{course.id}" if course else f"{settings.FRONTEND_URL}/learning"


def send_payment_confirmed_email(payment):
    send_email(
        payment.student, f"Payment confirmed: you're enrolled in {payment.course_title}",
        [
            f"We've received your payment of {payment.currency} {payment.amount:.2f} "
            f"via {payment.get_provider_display()} for \"{payment.course_title}\".",
            f"Payment reference: {payment.reference}\nDate: {payment.paid_at:%d %B %Y, %H:%M} UTC",
            "Your enrollment is confirmed and every lesson is now unlocked. Keep this email as your receipt.",
        ],
        ("Start learning", course_link(payment.course)),
    )


def send_enrollment_email(student, course):
    """Confirmation for free courses, which need no payment."""
    send_email(
        student, f"You're enrolled in {course.title}",
        [f"Your enrollment in \"{course.title}\" is confirmed. Every lesson is now unlocked."],
        ("Start learning", course_link(course)),
    )


def send_bank_transfer_received_email(payment):
    send_email(
        payment.student, "We've received your bank transfer details",
        [
            f"Thanks! We've received your transfer details for \"{payment.course_title}\" "
            f"({payment.currency} {payment.amount:.2f}, reference {payment.reference}).",
            "Our team will check it against our bank statement, usually within one business day. "
            "We'll email you as soon as it's confirmed and your enrollment is active.",
        ],
    )


def send_bank_transfer_rejected_email(payment):
    reason = f"Reason: {payment.review_note}" if payment.review_note else "We couldn't match it to a transfer in our account."
    send_email(
        payment.student, "We couldn't confirm your bank transfer",
        [
            f"We weren't able to confirm your bank transfer for \"{payment.course_title}\" (reference {payment.reference}).",
            reason,
            "If you believe this is a mistake, reply to this email with your transfer receipt, or pay again from the course page.",
        ],
        ("Open the course", course_link(payment.course)),
    )
