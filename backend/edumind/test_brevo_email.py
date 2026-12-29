from unittest import mock

import httpx
from django.core import mail
from django.core.mail import EmailMultiAlternatives
from django.test import SimpleTestCase, override_settings


@override_settings(EMAIL_BACKEND="edumind.brevo_email.BrevoEmailBackend", BREVO_API_KEY="test-key")
class BrevoEmailBackendTests(SimpleTestCase):
    def message(self):
        m = EmailMultiAlternatives("Hello", "Plain text", "EduMind AI <hello@edumind.test>", ["Ada <ada@example.com>"])
        m.attach_alternative("<p>HTML</p>", "text/html")
        m.attach("receipt.txt", "paid", "text/plain")
        return m

    @mock.patch("edumind.brevo_email.httpx.post")
    def test_sends_through_the_api(self, post):
        post.return_value = httpx.Response(201, request=httpx.Request("POST", "https://api.brevo.com"))
        self.assertEqual(self.message().send(), 1)
        payload, headers = post.call_args.kwargs["json"], post.call_args.kwargs["headers"]
        self.assertEqual(headers["api-key"], "test-key")
        self.assertEqual(payload["sender"], {"email": "hello@edumind.test", "name": "EduMind AI"})
        self.assertEqual(payload["to"], [{"email": "ada@example.com", "name": "Ada"}])
        self.assertEqual((payload["textContent"], payload["htmlContent"]), ("Plain text", "<p>HTML</p>"))
        self.assertEqual(payload["attachment"], [{"name": "receipt.txt", "content": "cGFpZA=="}])

    @mock.patch("edumind.brevo_email.httpx.post")
    def test_a_refusal_raises_unless_silent(self, post):
        post.return_value = httpx.Response(400, text='{"message":"sender not valid"}',
                                           request=httpx.Request("POST", "https://api.brevo.com"))
        with self.assertLogs("edumind.brevo_email", "ERROR") as logs, self.assertRaises(httpx.HTTPStatusError):
            self.message().send()
        self.assertIn("sender not valid", logs.output[0])
        with self.assertLogs("edumind.brevo_email", "ERROR"):
            self.assertEqual(self.message().send(fail_silently=True), 0)
        self.assertEqual(mail.outbox, [])
