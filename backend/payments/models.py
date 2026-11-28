import secrets

from django.conf import settings
from django.db import models

from .validators import validate_proof_upload


def payment_reference() -> str:
    return f"EDM-PAY-{secrets.token_hex(5).upper()}"


class Payment(models.Model):
    """One attempt to pay for a course. A student is enrolled in a paid course only
    once one of their payments for it is SUCCESSFUL."""

    class Provider(models.TextChoices):
        FLUTTERWAVE = "flutterwave", "Flutterwave"
        PAYPAL = "paypal", "PayPal"
        BANK_TRANSFER = "bank_transfer", "Bank transfer"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        AWAITING_REVIEW = "awaiting_review", "Awaiting review"
        SUCCESSFUL = "successful", "Successful"
        FAILED = "failed", "Failed"

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payments")
    # Payments are financial records: keep them (and the title) even if the course is deleted.
    course = models.ForeignKey("courses.Course", on_delete=models.SET_NULL, null=True, related_name="payments")
    course_title = models.CharField(max_length=160)
    reference = models.CharField(max_length=32, unique=True, default=payment_reference, editable=False)
    provider = models.CharField(max_length=20, choices=Provider.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    currency = models.CharField(max_length=3)
    # Flutterwave transaction id or PayPal order id.
    provider_reference = models.CharField(max_length=64, blank=True)
    # Bank transfers: who sent the money, plus an optional receipt for the reviewer.
    payer_name = models.CharField(max_length=120, blank=True)
    proof = models.FileField(upload_to="payment_proofs/", blank=True, null=True, validators=[validate_proof_upload])
    review_note = models.CharField(max_length=255, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["student", "course", "status"])]

    def __str__(self):
        return f"{self.reference} {self.course_title} ({self.get_status_display()})"
