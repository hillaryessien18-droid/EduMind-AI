"""Flutterwave and PayPal REST clients. Secrets stay server-side; the browser only ever
sees a hosted checkout URL. A payment counts only after we confirm it with the gateway
ourselves, never because the browser says so."""
import logging
from decimal import Decimal

import httpx
from django.conf import settings

logger = logging.getLogger(__name__)
TIMEOUT = 20


class GatewayError(Exception):
    """The gateway is unreachable, misconfigured or refused the request."""


# Outcomes of asking a gateway about a payment: (PAID, its transaction id), (PENDING, None) or (FAILED, None).
PAID, PENDING, FAILED = "paid", "pending", "failed"


def money(amount: Decimal) -> str:
    return f"{amount:.2f}"


def return_url(payment, **extra) -> str:
    query = "&".join(f"{k}={v}" for k, v in {"reference": payment.reference, **extra}.items())
    return f"{settings.FRONTEND_URL}/payments/return?{query}"


def _request(method: str, url: str, **kwargs) -> dict:
    try:
        res = httpx.request(method, url, timeout=TIMEOUT, **kwargs)
    except httpx.HTTPError as exc:
        logger.warning("Payment gateway unreachable: %s %s (%s)", method, url, exc)
        raise GatewayError("The payment provider is unreachable. Please try again.") from exc
    if res.status_code >= 400:
        logger.warning("Payment gateway error %s on %s %s: %s", res.status_code, method, url, res.text[:500])
        raise GatewayError("The payment provider rejected the request.")
    return res.json()


class Flutterwave:
    BASE = "https://api.flutterwave.com/v3"

    @staticmethod
    def enabled() -> bool:
        return bool(settings.FLUTTERWAVE_SECRET_KEY)

    @classmethod
    def _headers(cls):
        return {"Authorization": f"Bearer {settings.FLUTTERWAVE_SECRET_KEY}"}

    @classmethod
    def create_checkout(cls, payment) -> str:
        """Start a Flutterwave Standard checkout and return its hosted payment link."""
        data = _request("POST", f"{cls.BASE}/payments", headers=cls._headers(), json={
            "tx_ref": payment.reference,
            "amount": money(payment.amount),
            "currency": payment.currency,
            "redirect_url": return_url(payment),
            "customer": {"email": payment.student.email, "name": payment.student.display_name},
            "customizations": {"title": "EduMind AI", "description": payment.course_title},
        })
        try:
            return data["data"]["link"]
        except (KeyError, TypeError) as exc:
            raise GatewayError("Flutterwave did not return a checkout link.") from exc

    @classmethod
    def confirm(cls, payment) -> tuple[str, str | None]:
        """Look the transaction up by our own reference. PAID only if it succeeded for the
        full amount and currency; PENDING while Flutterwave is still processing it."""
        try:
            res = httpx.get(
                f"{cls.BASE}/transactions/verify_by_reference", params={"tx_ref": payment.reference},
                headers=cls._headers(), timeout=TIMEOUT,
            )
        except httpx.HTTPError as exc:
            raise GatewayError("Flutterwave is unreachable. Please try again.") from exc
        if res.status_code in (400, 404):
            return FAILED, None  # No transaction for this reference (e.g. an abandoned checkout).
        if res.status_code >= 400:
            raise GatewayError("Could not confirm the payment with Flutterwave.")
        tx = res.json().get("data") or {}
        if tx.get("status") == "pending":
            return PENDING, None
        ok = (
            tx.get("status") == "successful"
            and tx.get("tx_ref") == payment.reference
            and tx.get("currency") == payment.currency
            and Decimal(str(tx.get("amount", "0"))) >= payment.amount
        )
        return (PAID, str(tx.get("id"))) if ok else (FAILED, None)


class PayPal:
    @staticmethod
    def enabled() -> bool:
        return bool(settings.PAYPAL_CLIENT_ID and settings.PAYPAL_CLIENT_SECRET)

    @staticmethod
    def base() -> str:
        live = settings.PAYPAL_MODE == "live"
        return "https://api-m.paypal.com" if live else "https://api-m.sandbox.paypal.com"

    @classmethod
    def _headers(cls) -> dict:
        data = _request(
            "POST", f"{cls.base()}/v1/oauth2/token", data={"grant_type": "client_credentials"},
            auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_CLIENT_SECRET),
        )
        return {"Authorization": f"Bearer {data['access_token']}"}

    @classmethod
    def create_checkout(cls, payment) -> tuple[str, str]:
        """Create an order and return (order id, approval URL)."""
        order = _request("POST", f"{cls.base()}/v2/checkout/orders", headers=cls._headers(), json={
            "intent": "CAPTURE",
            "purchase_units": [{
                "reference_id": payment.reference,
                "custom_id": payment.reference,
                "description": payment.course_title[:127],
                "amount": {"currency_code": payment.currency, "value": money(payment.amount)},
            }],
            "application_context": {
                "brand_name": "EduMind AI",
                "user_action": "PAY_NOW",
                "shipping_preference": "NO_SHIPPING",
                "return_url": return_url(payment),
                "cancel_url": return_url(payment, cancelled=1),
            },
        })
        approve = next((link["href"] for link in order.get("links", []) if link.get("rel") in ("approve", "payer-action")), None)
        if not approve:
            raise GatewayError("PayPal did not return an approval link.")
        return order["id"], approve

    @classmethod
    def confirm(cls, payment) -> tuple[str, str | None]:
        """Capture the approved order (idempotent if already captured). PAID with the capture id
        when the full amount was captured for this payment; PENDING while PayPal holds it."""
        headers = cls._headers()
        url = f"{cls.base()}/v2/checkout/orders/{payment.provider_reference}"
        try:
            order = _request("POST", f"{url}/capture", headers={**headers, "PayPal-Request-Id": payment.reference}, json={})
        except GatewayError:
            # Not approved yet, or already captured: read the order's current state instead.
            order = _request("GET", url, headers=headers)
        if order.get("status") != "COMPLETED":
            return FAILED, None
        for unit in order.get("purchase_units", []):
            if unit.get("reference_id") != payment.reference:
                continue
            for capture in unit.get("payments", {}).get("captures", []):
                amount = capture.get("amount", {})
                if amount.get("currency_code") != payment.currency or Decimal(amount.get("value", "0")) < payment.amount:
                    continue
                if capture.get("status") == "COMPLETED":
                    return PAID, capture.get("id")
                if capture.get("status") == "PENDING":
                    return PENDING, None
        return FAILED, None


GATEWAYS = {"flutterwave": Flutterwave, "paypal": PayPal}


def bank_transfer_enabled() -> bool:
    return bool(settings.BANK_TRANSFER["account_number"])
