"""Create demo tutors, categories and published courses so the course manager isn't empty.

Usage: python manage.py seed_demo
Demo accounts use the password given by --password (default: EduMind-demo-2026).
Safe to re-run: existing courses only get missing photos, schedules and outlines filled in.
Also creates fictional demo learners (who can't sign in) enrolled across the courses, and gives the
demo student one finished course with its certificate so every feature has something to show.
"""
import random
import re
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import StudentProfile, TutorProfile, User
from courses.demo_content import COURSES
from courses.demo_content.tutors import TUTORS
from courses.models import Category, Certificate, Course, Enrollment, Lesson, LessonProgress, Module

CATEGORIES = [
    ("Design", "orange"), ("Development", "purple"), ("Machine Learning", "green"),
    ("Architecture", "amber"), ("Management", "teal"), ("Marketing", "blue"), ("Cybersecurity", "emerald"),
]

SEED_IMAGES = Path(__file__).resolve().parents[2] / "seed_images"
# Earlier versions of this command created "Module 1" / "Lesson 1.1" placeholders and this description.
PLACEHOLDER_MODULE = re.compile(r"^Module \d+$")
PLACEHOLDER_DESCRIPTION = "A practical, project-based course on"

LEARNER_FIRST = ["Ada", "Tunde", "Chloe", "Mateo", "Aisha", "Liam", "Zara", "Kofi", "Mei", "Noah",
                 "Fatima", "Ethan", "Yuki", "Ibrahim", "Sara", "Diego", "Nia", "Oliver", "Leila", "Samuel"]
LEARNER_LAST = ["Adeyemi", "Brown", "Chen", "Diallo", "Evans", "Fernandes", "Garcia", "Hassan", "Ivanova", "Johnson"]
DEMO_LEARNERS = 60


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
            expertise, bio = TUTORS.get((first, last), (spec["category"], ""))
            profile, _ = TutorProfile.objects.get_or_create(user=tutor, defaults={"expertise": expertise})
            if not profile.bio:
                profile.bio = bio
                profile.expertise = expertise
                profile.save()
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
            email="student@demo.edumind.ai", defaults={"first_name": "Demo", "last_name": "Student", "email_verified": True}
        )
        if created:
            student.set_password(password)
            student.save()
            StudentProfile.objects.create(user=student)
        self.seed_learners()
        self.seed_student_progress(student)
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(COURSES)} courses. Demo password: {password}"))

    def seed_learners(self):
        """Fictional learners enrolled across the catalog so course and tutor student counts aren't all zero."""
        rng = random.Random(2026)
        courses = list(Course.objects.filter(status=Course.Status.PUBLISHED, title__in=[c["title"] for c in COURSES]))
        for n in range(1, DEMO_LEARNERS + 1):
            learner, created = User.objects.get_or_create(
                email=f"learner{n}@demo.edumind.ai",
                defaults={"first_name": rng.choice(LEARNER_FIRST), "last_name": rng.choice(LEARNER_LAST)},
            )
            if created:
                learner.set_unusable_password()
                learner.save()
                StudentProfile.objects.create(user=learner)
            for course in rng.sample(courses, k=rng.randint(1, 4)):
                Enrollment.objects.get_or_create(student=learner, course=course)

    def seed_student_progress(self, student):
        """Give a fresh demo student one finished course (with certificate) and one in progress."""
        if Enrollment.objects.filter(student=student).exists():
            return
        finished = Course.objects.filter(title="Introduction to UI/UX Design").first()
        started = Course.objects.filter(title="Python Programming from Scratch").first()
        now = timezone.now()
        for course, lessons_done in ((finished, None), (started, 3)):
            if not course:
                continue
            Enrollment.objects.create(student=student, course=course)
            lessons = list(Lesson.objects.filter(module__course=course).order_by("module__order", "order"))
            for i, lesson in enumerate(lessons[:lessons_done]):
                LessonProgress.objects.create(
                    student=student, lesson=lesson, completed=True,
                    completed_at=now - timedelta(days=len(lessons) - i), time_spent_seconds=lesson.estimated_minutes * 60,
                )
            Certificate.issue_if_complete(student, course)
