from io import StringIO
from unittest import mock
from urllib.parse import parse_qs, urlparse

from django.core import mail
from django.core.management import CommandError, call_command
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import User


class AuthTests(APITestCase):
    def test_register_returns_tokens_and_creates_student_profile(self):
        res = self.client.post(reverse("register"), {
            "email": "Ada@Example.com", "password": "Str0ng-pass!", "first_name": "Ada",
        })
        self.assertEqual(res.status_code, 201)
        self.assertIn("access", res.data["tokens"])
        user = User.objects.get(email="ada@example.com")
        self.assertEqual(user.role, "student")
        self.assertTrue(hasattr(user, "student_profile"))

    def test_cannot_self_register_as_admin(self):
        res = self.client.post(reverse("register"), {
            "email": "x@example.com", "password": "Str0ng-pass!", "role": "admin",
        })
        self.assertEqual(res.status_code, 400)

    def test_login_and_me(self):
        User.objects.create_user(email="s@example.com", password="Str0ng-pass!")
        res = self.client.post(reverse("login"), {"email": "s@example.com", "password": "Str0ng-pass!"})
        self.assertEqual(res.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['access']}")
        me = self.client.get(reverse("me"))
        self.assertEqual(me.data["email"], "s@example.com")

    def test_me_requires_auth(self):
        self.assertEqual(self.client.get(reverse("me")).status_code, 401)


class EmailVerificationTests(APITestCase):
    def register(self):
        return self.client.post(reverse("register"), {
            "email": "ada@example.com", "password": "Str0ng-pass!", "first_name": "Ada",
        })

    def confirmation_params(self):
        link = next(line for line in mail.outbox[0].body.splitlines() if "/verify-email?" in line)
        query = parse_qs(urlparse(link.split(": ", 1)[1]).query)
        return {"uid": query["uid"][0], "token": query["token"][0]}

    def test_registration_emails_a_confirmation_link_to_the_registered_address(self):
        self.register()
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ada@example.com"])
        self.assertIn("Confirm your email", mail.outbox[0].subject)
        self.assertFalse(User.objects.get().email_verified)

    def test_confirming_verifies_and_sends_welcome_once(self):
        self.register()
        params = self.confirmation_params()
        res = self.client.post(reverse("verify-email"), params)
        self.assertEqual(res.status_code, 200)
        self.assertTrue(User.objects.get().email_verified)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn("Welcome", mail.outbox[1].subject)
        self.assertEqual(mail.outbox[1].to, ["ada@example.com"])
        # Reusing the link is harmless and doesn't send a second welcome.
        self.assertEqual(self.client.post(reverse("verify-email"), params).status_code, 200)
        self.assertEqual(len(mail.outbox), 2)

    def test_bad_token_is_rejected(self):
        self.register()
        params = {**self.confirmation_params(), "token": "nope"}
        self.assertEqual(self.client.post(reverse("verify-email"), params).status_code, 400)
        self.assertFalse(User.objects.get().email_verified)

    def test_resend_verification(self):
        user = User.objects.create_user(email="s@example.com", password="Str0ng-pass!")
        self.client.force_authenticate(user)
        self.assertEqual(self.client.post(reverse("resend-verification")).status_code, 200)
        self.assertEqual(mail.outbox[0].to, ["s@example.com"])
        user.email_verified = True
        user.save()
        self.assertEqual(self.client.post(reverse("resend-verification")).status_code, 400)

    def test_signing_in_unverified_resends_the_link_at_most_every_30_minutes(self):
        from datetime import timedelta

        from django.utils import timezone

        self.register()
        login = {"email": "ada@example.com", "password": "Str0ng-pass!"}
        self.assertEqual(self.client.post(reverse("login"), login).status_code, 200)
        self.assertEqual(len(mail.outbox), 1)  # the registration email is still fresh
        User.objects.update(verification_sent_at=timezone.now() - timedelta(minutes=31))
        self.assertEqual(self.client.post(reverse("login"), login).status_code, 200)
        self.assertEqual(len(mail.outbox), 2)
        self.assertIn("Confirm your email", mail.outbox[1].subject)
        User.objects.update(email_verified=True, verification_sent_at=None)
        self.client.post(reverse("login"), login)
        self.assertEqual(len(mail.outbox), 2)  # verified users get no more links

    def test_wrong_password_sends_nothing(self):
        self.register()
        res = self.client.post(reverse("login"), {"email": "ada@example.com", "password": "wrong"})
        self.assertEqual(res.status_code, 401)
        self.assertEqual(len(mail.outbox), 1)


class EnsureAdminTests(TestCase):
    def run_with(self, **env):
        with mock.patch.dict("os.environ", env):
            call_command("ensure_admin", stdout=StringIO())

    def test_creates_then_resets_the_admin(self):
        self.run_with(ADMIN_EMAIL="Owner@Example.com", ADMIN_PASSWORD="First-pass-2026!")
        admin = User.objects.get(email="owner@example.com")
        self.assertTrue(admin.is_superuser and admin.is_staff and admin.email_verified)
        self.assertEqual(admin.role, User.Role.ADMIN)
        self.run_with(ADMIN_EMAIL="owner@example.com", ADMIN_PASSWORD="Second-pass-2026!")
        admin.refresh_from_db()
        self.assertTrue(admin.check_password("Second-pass-2026!"))
        self.assertEqual(User.objects.count(), 1)

    def test_refuses_a_weak_password(self):
        with self.assertRaises(CommandError):
            self.run_with(ADMIN_EMAIL="owner@example.com", ADMIN_PASSWORD="123")
        self.assertFalse(User.objects.exists())
