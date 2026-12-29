"""Django email backend that sends through Brevo's HTTPS API instead of SMTP.

Hosts such as Render's free plan block outbound SMTP ports, but never HTTPS, so this keeps
confirmation and receipt emails working there. Enabled by setting BREVO_API_KEY.
"""
import base64
import logging
from email.utils import getaddresses, parseaddr

import httpx
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger(__name__)

API_URL = "https://api.brevo.com/v3/smtp/email"


def _contacts(addresses):
    return [{"email": email, **({"name": name} if name else {})} for name, email in getaddresses(addresses) if email]


class BrevoEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages:
            try:
                response = httpx.post(
                    API_URL, json=self._payload(message), timeout=settings.EMAIL_TIMEOUT,
                    headers={"api-key": settings.BREVO_API_KEY, "accept": "application/json"},
                )
                response.raise_for_status()
                sent += 1
            except Exception as e:
                # Brevo explains a refusal (e.g. an unconfirmed sender) in the response body.
                detail = getattr(getattr(e, "response", None), "text", "")
                logger.error("Brevo refused the email %r: %s %s", message.subject, e, detail[:300])
                if not self.fail_silently:
                    raise
        return sent

    @staticmethod
    def _payload(message):
        name, email = parseaddr(message.from_email or settings.DEFAULT_FROM_EMAIL)
        payload = {
            "sender": {"email": email, **({"name": name} if name else {})},
            "to": _contacts(message.to),
            "subject": message.subject,
            "textContent": message.body,
        }
        for content, mimetype in getattr(message, "alternatives", []):
            if mimetype == "text/html":
                payload["htmlContent"] = content
        if message.cc:
            payload["cc"] = _contacts(message.cc)
        if message.bcc:
            payload["bcc"] = _contacts(message.bcc)
        if message.reply_to:
            payload["replyTo"] = _contacts(message.reply_to[:1])[0]
        attachments = []
        for item in message.attachments:
            if isinstance(item, tuple):  # (filename, content, mimetype); prebuilt MIME parts are skipped
                filename, content = item[0], item[1]
                data = content.encode() if isinstance(content, str) else content
                attachments.append({"name": filename, "content": base64.b64encode(data).decode()})
        if attachments:
            payload["attachment"] = attachments
        return payload
