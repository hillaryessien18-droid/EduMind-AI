from django.contrib import admin, messages

from .models import Payment
from .services import mark_failed, mark_successful


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Bank transfers land here as "Awaiting review": check the bank statement, then approve or reject."""

    list_display = ["reference", "student", "course_title", "provider", "amount", "currency", "status", "payer_name", "created_at"]
    list_filter = ["status", "provider"]
    search_fields = ["reference", "student__email", "course_title", "payer_name", "provider_reference"]
    readonly_fields = [
        "reference", "student", "course", "course_title", "provider", "amount", "currency", "provider_reference",
        "payer_name", "proof", "status", "reviewed_by", "paid_at", "created_at", "updated_at",
    ]
    fields = readonly_fields + ["review_note"]
    actions = ["approve_bank_transfers", "reject_bank_transfers"]

    def has_add_permission(self, request):
        return False

    def _awaiting(self, queryset):
        return queryset.filter(provider=Payment.Provider.BANK_TRANSFER, status=Payment.Status.AWAITING_REVIEW)

    @admin.action(description="Approve selected bank transfers (enrolls the student and emails them)")
    def approve_bank_transfers(self, request, queryset):
        payments = list(self._awaiting(queryset))
        for payment in payments:
            mark_successful(payment, reviewer=request.user)
        self.message_user(request, f"Approved {len(payments)} bank transfer(s).", messages.SUCCESS)

    @admin.action(description="Reject selected bank transfers (emails the student the review note)")
    def reject_bank_transfers(self, request, queryset):
        payments = list(self._awaiting(queryset))
        for payment in payments:
            mark_failed(payment, payment.review_note, reviewer=request.user)
        self.message_user(request, f"Rejected {len(payments)} bank transfer(s).", messages.WARNING)
