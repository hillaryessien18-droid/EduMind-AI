"""Create or update the site admin from ADMIN_EMAIL and ADMIN_PASSWORD, for hosts without a shell.

Usage: python manage.py ensure_admin   (build.sh runs it on each deploy when ADMIN_EMAIL is set)
The account always ends up a confirmed superuser whose password is ADMIN_PASSWORD, so changing
that setting and redeploying also resets a forgotten password.
"""
import os

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from accounts.models import User


class Command(BaseCommand):
    help = "Create or update the admin account from ADMIN_EMAIL and ADMIN_PASSWORD."

    def handle(self, *args, **options):
        email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
        password = os.environ.get("ADMIN_PASSWORD", "")
        if not email or not password:
            raise CommandError("Set both ADMIN_EMAIL and ADMIN_PASSWORD.")
        user = User.objects.filter(email__iexact=email).first() or User(email=email)
        try:
            validate_password(password, user)
        except ValidationError as e:
            raise CommandError("ADMIN_PASSWORD is too weak: " + " ".join(e.messages))
        created = user.pk is None
        user.set_password(password)
        user.is_staff = user.is_superuser = user.is_active = True
        user.role = User.Role.ADMIN
        user.email_verified = True
        user.save()
        self.stdout.write(f"Admin account {'created' if created else 'updated'}.")
