"""Multiply every course price by an exchange rate, e.g. after switching PAYMENT_CURRENCY from USD to NGN.

Usage: python manage.py convert_prices --rate 1500 [--round-to 500] [--dry-run]
Past payments keep the amount and currency they were made in; only course prices change.
"""
from decimal import ROUND_HALF_UP, Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from courses.models import Course


def convert(price, rate: Decimal, step: Decimal):
    if price is None:
        return None
    return ((price * rate) / step).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * step


class Command(BaseCommand):
    help = "Convert every course price by an exchange rate."

    def add_arguments(self, parser):
        parser.add_argument("--rate", type=Decimal, required=True, help="New-currency units per old-currency unit.")
        parser.add_argument("--round-to", type=Decimal, default=Decimal("1"), help="Round each price to a multiple of this.")
        parser.add_argument("--dry-run", action="store_true", help="Show the new prices without saving them.")

    @transaction.atomic
    def handle(self, *args, rate, round_to, dry_run, **options):
        courses = list(Course.objects.order_by("title"))
        for course in courses:
            new_price, new_original = convert(course.price, rate, round_to), convert(course.original_price, rate, round_to)
            self.stdout.write(f"{course.title}: {course.price} -> {new_price}")
            course.price, course.original_price = new_price, new_original
        if dry_run:
            self.stdout.write(self.style.WARNING("Dry run: nothing saved."))
            return
        Course.objects.bulk_update(courses, ["price", "original_price"])
        self.stdout.write(self.style.SUCCESS(f"Converted {len(courses)} course prices at {rate}."))
