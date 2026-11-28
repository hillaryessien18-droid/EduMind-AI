"""Create demo tutors, categories and published courses so the course manager isn't empty.

Usage: python manage.py seed_demo
Demo accounts use the password given by --password (default: EduMind-demo-2026).
Safe to re-run: existing courses only get missing photos, schedules and outlines filled in.
"""
import re
from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import StudentProfile, TutorProfile, User
from courses.demo_content import COURSES
from courses.models import Category, Course, Lesson, Module

CATEGORIES = [
    ("Design", "orange"), ("Development", "purple"), ("Machine Learning", "green"),
    ("Architecture", "amber"), ("Management", "teal"), ("Marketing", "blue"), ("Cybersecurity", "emerald"),
]

SEED_IMAGES = Path(__file__).resolve().parents[2] / "seed_images"
# Earlier versions of this command created "Module 1" / "Lesson 1.1" placeholders and this description.
PLACEHOLDER_MODULE = re.compile(r"^Module \d+$")
PLACEHOLDER_DESCRIPTION = "A practical, project-based course on"


def has_placeholder_outline(course):
    titles = list(course.modules.values_list("title", flat=True))
    return not titles or all(PLACEHOLDER_MODULE.match(t) for t in titles)


def build_outline(course, modules):
    course.modules.all().delete()
    for m_order, (module_title, lessons) in enumerate(modules, start=1):
        module = Module.objects.create(course=course, title=module_title, order=m_order)
        Lesson.objects.bulk_create(
            Lesson(module=module, order=l_order, title=title, estimated_minutes=minutes, content=content)
            for l_order, (title, minutes, content) in enumerate(lessons, start=1)
        )


class Command(BaseCommand):
    help = "Seed demo categories, tutors and courses."

    def add_arguments(self, parser):
        parser.add_argument("--password", default="EduMind-demo-2026")

    @transaction.atomic
    def handle(self, *args, password, **options):
        cats = {}
        for name, color in CATEGORIES:
            cats[name], _ = Category.objects.get_or_create(name=name, defaults={"color": color})

        for spec in COURSES:
            first, last = spec["tutor"]
            email = f"{first.lower()}.{last.lower()}@demo.edumind.ai"
            tutor, created = User.objects.get_or_create(
                email=email, defaults={"first_name": first, "last_name": last, "role": User.Role.TUTOR}
            )
            if created:
                tutor.set_password(password)
                tutor.save()
                TutorProfile.objects.create(user=tutor, expertise=spec["category"])
            course, _ = Course.objects.get_or_create(
                title=spec["title"],
                defaults={
                    "category": cats[spec["category"]], "instructor": tutor, "status": Course.Status.PUBLISHED,
                    "price": Decimal(spec["price"]), "original_price": Decimal(spec["original_price"]),
                    "level": spec["level"], "description": spec["description"],
                },
            )
            if not course.description or course.description.startswith(PLACEHOLDER_DESCRIPTION):
                course.description = spec["description"]
                course.level = spec["level"]
            if course.class_hours is None:
                course.class_hours = spec["class_hours"]
            if course.duration_weeks is None:
                course.duration_weeks = spec["duration_weeks"]
            if not course.thumbnail:
                with open(SEED_IMAGES / spec["image"], "rb") as f:
                    course.thumbnail.save(spec["image"], File(f), save=False)
            course.save()
            if has_placeholder_outline(course):
                build_outline(course, spec["modules"])

        student, created = User.objects.get_or_create(
            email="student@demo.edumind.ai", defaults={"first_name": "Demo", "last_name": "Student"}
        )
        if created:
            student.set_password(password)
            student.save()
            StudentProfile.objects.create(user=student)
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(COURSES)} courses. Demo password: {password}"))
