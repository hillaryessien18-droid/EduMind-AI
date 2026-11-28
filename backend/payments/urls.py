from django.urls import path

from .views import (
    BankTransferProofView,
    CheckoutView,
    FlutterwaveWebhookView,
    PaymentListView,
    PaymentOptionsView,
    VerifyPaymentView,
)

urlpatterns = [
    path("", PaymentListView.as_view(), name="payment-list"),
    path("options/", PaymentOptionsView.as_view(), name="payment-options"),
    path("checkout/", CheckoutView.as_view(), name="payment-checkout"),
    path("webhooks/flutterwave/", FlutterwaveWebhookView.as_view(), name="flutterwave-webhook"),
    path("<str:reference>/verify/", VerifyPaymentView.as_view(), name="payment-verify"),
    path("<str:reference>/bank-transfer/", BankTransferProofView.as_view(), name="payment-bank-transfer"),
]
