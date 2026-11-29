from unittest.mock import MagicMock, patch

from django.conf import settings
from django.contrib.admin.sites import AdminSite
from django.core import mail
from django.test import RequestFactory, override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from accounts.models import User
from courses.models import Course, Enrollment

from .admin import PaymentAdmin
from .gateways import Flutterwave, PayPal
from .models import Payment

BANK = {"bank_name": "Test Bank", "account_name": "EduMind AI Ltd", "account_number": "0123456789",
        "swift_code": "", "instructions": "Quote your reference."}
GATEWAYS_ON = dict(
    FLUTTERWAVE_SECRET_KEY="FLWSECK_TEST", FLUTTERWAVE_WEBHOOK_HASH="hook-secret",
    PAYPAL_CLIENT_ID="id", PAYPAL_CLIENT_SECRET="secret", BANK_TRANSFER=BANK,
)


@override_settings(**GATEWAYS_ON)
class PaymentTests(APITestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor", email_verified=True)
        self.student = User.objects.create_user(
            email="s@example.com", password="x", first_name="Sam", email_verified=True
        )
        self.course = Course.objects.create(title="Paid", instructor=self.tutor, status="published", price=80)
        self.free = Course.objects.create(title="Free", instructor=self.tutor, status="published", price=0)
        self.client.force_authenticate(self.student)

    def checkout(self, provider, course=None):
        return self.client.post(reverse("payment-checkout"), {"course": (course or self.course).id, "provider": provider})

    def enroll(self, course=None):
        return self.client.post(reverse("course-enroll", args=[(course or self.course).id]))

    # --- Enrollment gate -------------------------------------------------

    def test_paid_course_cannot_be_enrolled_without_payment(self):
        res = self.enroll()
        self.assertEqual(res.status_code, 402)
        self.assertTrue(res.data["payment_required"])
        self.assertFalse(Enrollment.objects.exists())

    def test_free_course_enrolls_directly_and_emails_confirmation(self):
        self.assertEqual(self.enroll(self.free).status_code, 201)
        self.assertEqual(mail.outbox[0].to, ["s@example.com"])
        self.assertIn("enrolled in Free", mail.outbox[0].subject)

    def test_unverified_student_cannot_enroll_or_pay(self):
        self.student.email_verified = False
        self.student.save()
        self.assertEqual(self.enroll(self.free).status_code, 403)
        self.assertEqual(self.checkout("paypal").status_code, 403)

    def test_instructor_can_enroll_in_own_paid_course(self):
        self.client.force_authenticate(self.tutor)
        self.assertEqual(self.enroll().status_code, 201)

    # --- Flutterwave -----------------------------------------------------

    @patch("payments.gateways.Flutterwave.create_checkout", return_value="https://checkout.flutterwave.com/x")
    def test_flutterwave_checkout_returns_hosted_link(self, create):
        res = self.checkout("flutterwave")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["redirect_url"], "https://checkout.flutterwave.com/x")
        payment = Payment.objects.get()
        self.assertEqual((payment.amount, payment.currency, payment.status), (80, settings.PAYMENT_CURRENCY, "pending"))

    @patch("payments.gateways.Flutterwave.create_checkout", return_value="https://checkout.flutterwave.com/x")
    @patch("payments.gateways.Flutterwave.confirm", return_value=("paid", "4455"))
    def test_verified_flutterwave_payment_enrolls_and_emails_receipt(self, confirm, create):
        ref = self.checkout("flutterwave").data["reference"]
        res = self.client.post(reverse("payment-verify", args=[ref]))
        self.assertEqual(res.data["status"], "successful")
        self.assertTrue(Enrollment.objects.filter(student=self.student, course=self.course).exists())
        self.assertEqual(Payment.objects.get().provider_reference, "4455")
        self.assertEqual(mail.outbox[0].to, ["s@example.com"])
        self.assertIn("Payment confirmed", mail.outbox[0].subject)
        self.assertIn(ref, mail.outbox[0].body)
        # Verifying again doesn't re-send the receipt.
        self.client.post(reverse("payment-verify", args=[ref]))
        self.assertEqual(len(mail.outbox), 1)
        # Leaving and re-joining a paid course doesn't charge twice.
        self.client.delete(reverse("course-enroll", args=[self.course.id]))
        self.assertEqual(self.enroll().status_code, 201)

    @patch("payments.gateways.Flutterwave.create_checkout", return_value="https://checkout.flutterwave.com/x")
    @patch("payments.gateways.Flutterwave.confirm", return_value=("failed", None))
    def test_unconfirmed_payment_fails_and_does_not_enroll(self, confirm, create):
        ref = self.checkout("flutterwave").data["reference"]
        res = self.client.post(reverse("payment-verify", args=[ref]))
        self.assertEqual(res.data["status"], "failed")
        self.assertFalse(Enrollment.objects.exists())
        self.assertEqual(len(mail.outbox), 0)

    @patch("payments.gateways.Flutterwave.create_checkout", return_value="https://checkout.flutterwave.com/x")
    @patch("payments.gateways.Flutterwave.confirm", return_value=("pending", None))
    def test_pending_payment_stays_pending_then_webhook_completes_it(self, confirm, create):
        ref = self.checkout("flutterwave").data["reference"]
        self.assertEqual(self.client.post(reverse("payment-verify", args=[ref])).data["status"], "pending")
        self.assertFalse(Enrollment.objects.exists())
        confirm.return_value = ("paid", "777")
        self.client.force_authenticate(None)
        body = {"event": "charge.completed", "data": {"tx_ref": ref}}
        self.client.post(reverse("flutterwave-webhook"), body, format="json", HTTP_VERIF_HASH="hook-secret")
        self.assertEqual(Payment.objects.get().status, "successful")
        self.assertTrue(Enrollment.objects.exists())

    @patch("payments.gateways.Flutterwave.confirm", return_value=("paid", "9001"))
    def test_flutterwave_webhook_requires_secret_hash(self, confirm):
        payment = Payment.objects.create(
            student=self.student, course=self.course, course_title="Paid", provider="flutterwave", amount=80, currency="USD",
        )
        url = reverse("flutterwave-webhook")
        body = {"event": "charge.completed", "data": {"tx_ref": payment.reference}}
        self.client.force_authenticate(None)
        self.assertEqual(self.client.post(url, body, format="json", HTTP_VERIF_HASH="wrong").status_code, 401)
        self.assertEqual(Payment.objects.get().status, "pending")
        self.assertEqual(self.client.post(url, body, format="json", HTTP_VERIF_HASH="hook-secret").status_code, 200)
        self.assertEqual(Payment.objects.get().status, "successful")
        self.assertTrue(Enrollment.objects.filter(student=self.student, course=self.course).exists())

    def test_cannot_verify_someone_elses_payment(self):
        other = User.objects.create_user(email="o@example.com", password="x", email_verified=True)
        payment = Payment.objects.create(
            student=other, course=self.course, course_title="Paid", provider="paypal", amount=80, currency="USD",
        )
        self.assertEqual(self.client.post(reverse("payment-verify", args=[payment.reference])).status_code, 404)

    # --- PayPal ----------------------------------------------------------

    @patch("payments.gateways.PayPal.create_checkout", return_value=("ORDER-1", "https://paypal.com/approve"))
    @patch("payments.gateways.PayPal.confirm", return_value=("paid", "CAPTURE-1"))
    def test_paypal_checkout_and_capture(self, confirm, create):
        res = self.checkout("paypal")
        self.assertEqual(res.data["redirect_url"], "https://paypal.com/approve")
        self.assertEqual(Payment.objects.get().provider_reference, "ORDER-1")
        res = self.client.post(reverse("payment-verify", args=[res.data["reference"]]))
        self.assertEqual(res.data["status"], "successful")
        self.assertTrue(Enrollment.objects.filter(student=self.student, course=self.course).exists())

    @patch("payments.gateways.PayPal.create_checkout", return_value=("ORDER-1", "https://paypal.com/approve"))
    def test_paypal_cancel_marks_failed(self, create):
        ref = self.checkout("paypal").data["reference"]
        res = self.client.post(reverse("payment-verify", args=[ref]), {"cancelled": True})
        self.assertEqual(res.data["status"], "failed")

    @override_settings(PAYPAL_CLIENT_ID="")
    def test_unconfigured_gateway_is_unavailable(self):
        self.assertEqual(self.checkout("paypal").status_code, 503)
        self.assertFalse(self.client.get(reverse("payment-options")).data["providers"]["paypal"])

    # --- Bank transfer ---------------------------------------------------

    def test_bank_transfer_flow_with_admin_approval(self):
        res = self.checkout("bank_transfer")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["bank"]["account_number"], "0123456789")
        ref = res.data["reference"]
        # Retrying checkout reuses the same reference.
        self.assertEqual(self.checkout("bank_transfer").data["reference"], ref)

        res = self.client.post(reverse("payment-bank-transfer", args=[ref]), {"payer_name": "Sam Doe"})
        self.assertEqual(res.data["status"], "awaiting_review")
        self.assertIn("received your bank transfer", mail.outbox[0].subject)
        self.assertEqual(self.enroll().status_code, 402)  # Not until an admin confirms it.
        self.assertEqual(self.checkout("paypal").status_code, 400)  # No double payment while under review.

        admin_user = User.objects.create_superuser(email="admin@example.com", password="x")
        request = RequestFactory().post("/")
        request.user = admin_user
        model_admin = PaymentAdmin(Payment, AdminSite())
        with patch.object(model_admin, "message_user"):
            model_admin.approve_bank_transfers(request, Payment.objects.all())
        payment = Payment.objects.get()
        self.assertEqual((payment.status, payment.reviewed_by), ("successful", admin_user))
        self.assertTrue(Enrollment.objects.filter(student=self.student, course=self.course).exists())
        self.assertIn("Payment confirmed", mail.outbox[1].subject)
        self.assertEqual(mail.outbox[1].to, ["s@example.com"])

    def test_rejected_bank_transfer_emails_student(self):
        ref = self.checkout("bank_transfer").data["reference"]
        self.client.post(reverse("payment-bank-transfer", args=[ref]), {"payer_name": "Sam Doe"})
        Payment.objects.update(review_note="No matching transfer found.")
        request = RequestFactory().post("/")
        request.user = User.objects.create_superuser(email="admin@example.com", password="x")
        model_admin = PaymentAdmin(Payment, AdminSite())
        with patch.object(model_admin, "message_user"):
            model_admin.reject_bank_transfers(request, Payment.objects.all())
        self.assertEqual(Payment.objects.get().status, "failed")
        self.assertIn("couldn't confirm", mail.outbox[1].subject)
        self.assertIn("No matching transfer found.", mail.outbox[1].body)
        self.assertFalse(Enrollment.objects.exists())

    def test_free_course_checkout_is_rejected(self):
        self.assertEqual(self.checkout("paypal", self.free).status_code, 400)


def fake_response(status_code=200, data=None):
    res = MagicMock(status_code=status_code)
    res.json.return_value = data or {}
    return res


@override_settings(**GATEWAYS_ON)
class GatewayConfirmationTests(APITestCase):
    """The gateway's own record must match our reference, amount and currency."""

    def setUp(self):
        student = User.objects.create_user(email="s@example.com", password="x")
        course = Course.objects.create(title="Paid", instructor=student, price=80)
        self.payment = Payment.objects.create(
            student=student, course=course, course_title="Paid", provider="flutterwave",
            amount=80, currency="USD", provider_reference="ORDER-1",
        )

    def flutterwave(self, **tx):
        data = {"id": 77, "status": "successful", "tx_ref": self.payment.reference, "currency": "USD", "amount": 80, **tx}
        with patch("payments.gateways.httpx.get", return_value=fake_response(data={"data": data})):
            return Flutterwave.confirm(self.payment)

    def test_flutterwave_accepts_matching_transaction(self):
        self.assertEqual(self.flutterwave(), ("paid", "77"))
        self.assertEqual(self.flutterwave(status="pending"), ("pending", None))

    def test_flutterwave_rejects_underpayment_wrong_currency_or_reference(self):
        for tx in ({"amount": 8}, {"currency": "NGN"}, {"tx_ref": "EDM-PAY-OTHER"}, {"status": "failed"}):
            self.assertEqual(self.flutterwave(**tx), ("failed", None), tx)

    def test_flutterwave_unknown_reference_is_not_paid(self):
        with patch("payments.gateways.httpx.get", return_value=fake_response(404)):
            self.assertEqual(Flutterwave.confirm(self.payment), ("failed", None))

    def paypal(self, value="80.00", currency="USD", reference=None):
        order = {"status": "COMPLETED", "purchase_units": [{
            "reference_id": reference or self.payment.reference,
            "payments": {"captures": [{"id": "CAP-1", "status": "COMPLETED",
                                       "amount": {"value": value, "currency_code": currency}}]},
        }]}
        responses = [fake_response(data={"access_token": "tok"}), fake_response(data=order)]
        with patch("payments.gateways.httpx.request", side_effect=responses):
            return PayPal.confirm(self.payment)

    def test_paypal_accepts_matching_capture(self):
        self.assertEqual(self.paypal(), ("paid", "CAP-1"))

    def test_paypal_rejects_mismatched_capture(self):
        self.assertEqual(self.paypal(value="1.00"), ("failed", None))
        self.assertEqual(self.paypal(currency="EUR"), ("failed", None))
        self.assertEqual(self.paypal(reference="EDM-PAY-OTHER"), ("failed", None))
