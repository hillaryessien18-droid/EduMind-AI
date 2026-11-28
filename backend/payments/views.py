import hmac
import logging

from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from courses.models import Course, Enrollment
from courses.views import visible_courses

from .gateways import FAILED, GATEWAYS, PAID, Flutterwave, GatewayError, PayPal, bank_transfer_enabled
from .models import Payment
from .serializers import BankTransferProofSerializer, CheckoutSerializer, PaymentSerializer
from .services import mark_failed, mark_successful, send_bank_transfer_received_email

logger = logging.getLogger(__name__)


def bank_details():
    return settings.BANK_TRANSFER if bank_transfer_enabled() else None


class PaymentOptionsView(APIView):
    """Which payment methods are switched on, for the checkout screen."""

    def get(self, request):
        return Response({
            "currency": settings.PAYMENT_CURRENCY,
            "providers": {
                "flutterwave": Flutterwave.enabled(),
                "paypal": PayPal.enabled(),
                "bank_transfer": bank_transfer_enabled(),
            },
            "bank": bank_details(),
        })


class PaymentListView(APIView):
    """The signed-in user's payment history."""

    def get(self, request):
        return Response(PaymentSerializer(Payment.objects.filter(student=request.user), many=True).data)


class CheckoutView(APIView):
    """Start paying for a course. Gateways return a hosted checkout URL to redirect to;
    bank transfer returns the account details and a reference to quote."""

    def post(self, request):
        data = CheckoutSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        user, provider = request.user, data.validated_data["provider"]
        if not user.email_verified:
            return Response(
                {"detail": "Confirm your email address before paying. We send your receipt there."},
                status=status.HTTP_403_FORBIDDEN,
            )
        course = get_object_or_404(visible_courses(user), pk=data.validated_data["course"])
        if course.status != Course.Status.PUBLISHED:
            return Response({"detail": "Course is not published."}, status=status.HTTP_400_BAD_REQUEST)
        if course.price <= 0:
            return Response({"detail": "This course is free. Enroll directly."}, status=status.HTTP_400_BAD_REQUEST)
        if Enrollment.objects.filter(student=user, course=course).exists():
            return Response({"detail": "You're already enrolled in this course."}, status=status.HTTP_400_BAD_REQUEST)
        if Payment.objects.filter(student=user, course=course, status=Payment.Status.AWAITING_REVIEW).exists():
            return Response(
                {"detail": "Your bank transfer for this course is being reviewed. We'll email you once it's confirmed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if provider == Payment.Provider.BANK_TRANSFER:
            if not bank_transfer_enabled():
                return Response({"detail": "Bank transfer is not available yet."}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
            # Reuse an open bank-transfer reference so the student quotes one number, however often they retry.
            payment = Payment.objects.filter(
                student=user, course=course, provider=provider, status=Payment.Status.PENDING, amount=course.price,
            ).first() or self.new_payment(user, course, provider)
            return Response({**PaymentSerializer(payment).data, "bank": bank_details()}, status=status.HTTP_201_CREATED)

        gateway = GATEWAYS[provider]
        if not gateway.enabled():
            return Response(
                {"detail": f"{Payment.Provider(provider).label} payments are not available yet."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        payment = self.new_payment(user, course, provider)
        try:
            if provider == Payment.Provider.PAYPAL:
                payment.provider_reference, url = PayPal.create_checkout(payment)
                payment.save(update_fields=["provider_reference", "updated_at"])
            else:
                url = Flutterwave.create_checkout(payment)
        except GatewayError as exc:
            mark_failed(payment, str(exc))
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        return Response({**PaymentSerializer(payment).data, "redirect_url": url}, status=status.HTTP_201_CREATED)

    @staticmethod
    def new_payment(user, course, provider):
        return Payment.objects.create(
            student=user, course=course, course_title=course.title, provider=provider,
            amount=course.price, currency=settings.PAYMENT_CURRENCY,
        )


class VerifyPaymentView(APIView):
    """Called when the student returns from the gateway. We ask the gateway ourselves
    whether the money arrived; query parameters from the redirect are never trusted."""

    def post(self, request, reference):
        payment = get_object_or_404(Payment, reference=reference, student=request.user)
        if payment.status == Payment.Status.PENDING and payment.provider in GATEWAYS:
            if request.data.get("cancelled"):
                mark_failed(payment, "Cancelled at checkout.")
            else:
                try:
                    outcome, provider_ref = GATEWAYS[payment.provider].confirm(payment)
                except GatewayError as exc:
                    return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
                if outcome == PAID:
                    payment = mark_successful(payment, provider_ref)
                elif outcome == FAILED:
                    mark_failed(payment, "The gateway did not confirm this payment.")
                # PENDING: leave it; the Flutterwave webhook (or a later check) completes it.
        payment.refresh_from_db()
        return Response(PaymentSerializer(payment).data)


class BankTransferProofView(APIView):
    """The student tells us they've made the transfer; an admin then confirms it."""

    def post(self, request, reference):
        payment = get_object_or_404(
            Payment, reference=reference, student=request.user, provider=Payment.Provider.BANK_TRANSFER,
        )
        if payment.status != Payment.Status.PENDING:
            return Response(
                {"detail": f"This payment is already {payment.get_status_display().lower()}."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = BankTransferProofSerializer(payment, data=request.data)
        serializer.is_valid(raise_exception=True)
        payment = serializer.save(status=Payment.Status.AWAITING_REVIEW)
        send_bank_transfer_received_email(payment)
        return Response(PaymentSerializer(payment).data)


class FlutterwaveWebhookView(APIView):
    """Backup for students who close the tab before returning: Flutterwave tells us
    about the charge, and we re-check it through the API before trusting it."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = []

    def post(self, request):
        expected = settings.FLUTTERWAVE_WEBHOOK_HASH
        if not expected or not hmac.compare_digest(request.headers.get("verif-hash", ""), expected):
            return Response(status=status.HTTP_401_UNAUTHORIZED)
        tx_ref = (request.data.get("data") or {}).get("tx_ref") or request.data.get("txRef")
        # FAILED too: a slow charge may settle after the return page already gave up on it.
        payment = Payment.objects.filter(
            reference=tx_ref, provider=Payment.Provider.FLUTTERWAVE,
            status__in=[Payment.Status.PENDING, Payment.Status.FAILED],
        ).first()
        if payment:
            try:
                outcome, provider_ref = Flutterwave.confirm(payment)
                if outcome == PAID:
                    mark_successful(payment, provider_ref)
            except GatewayError:
                logger.warning("Flutterwave webhook: could not confirm %s", tx_ref)
                return Response(status=status.HTTP_502_BAD_GATEWAY)  # Flutterwave retries.
        return Response({"received": True})
