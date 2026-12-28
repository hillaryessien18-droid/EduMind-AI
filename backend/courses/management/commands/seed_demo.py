"""Create demo tutors, categories and published courses so the course manager isn't empty.

Usage: python manage.py seed_demo
Demo accounts use the password given by --password (default: EduMind-demo-2026).
Safe to re-run: existing courses only get missing photos, schedules and outlines filled in.
Also creates fictional demo learners (who can't sign in) enrolled across the courses, a quiz and a
timed final test for every course, and gives the demo student one finished course with its
certificate and a few graded attempts so every feature has something to show.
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
from courses.demo_content.assessments import ASSESSMENTS
from courses.demo_content.tools import TOOLS
from courses.demo_content.tutors import TUTORS
from courses.demo_content.videos import VIDEOS
from courses.models import Category, Certificate, Course, Enrollment, Lesson, LessonProgress, Module
from courses.youtube import watch_url
from quizzes.grading import grade_attempt
from quizzes.models import Answer, Question, Quiz, QuizAttempt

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
FINAL_TEST_MINUTES = 15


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
        self.seed_videos()
        self.seed_tools()
        self.seed_learners()
        self.seed_assessments()
        self.seed_student_progress(student)
        self.seed_student_attempts(student)
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(COURSES)} courses. Demo password: {password}"))

    def seed_videos(self):
        """A YouTube video for each demo lesson. Lessons that already have one keep it."""
        lessons = Lesson.objects.filter(module__course__title__in=VIDEOS, video_url="").select_related("module__course")
        for lesson in lessons:
            vid = VIDEOS[lesson.module.course.title].get(lesson.title)
            if vid:
                lesson.video_url = watch_url(vid)
                lesson.save(update_fields=["video_url"])

    def seed_tools(self):
        """The software and resources for each demo topic. Topics that already list tools keep them."""
        for module in Module.objects.filter(course__title__in=TOOLS, tools=[]).select_related("course"):
            if tools := TOOLS[module.course.title].get(module.title):
                module.tools = tools
                module.save(update_fields=["tools"])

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

    def seed_assessments(self):
        """A quiz on each course's first module plus a timed final test. Courses that already
        have a quiz (or test) keep theirs, so tutors' own quizzes are never touched."""
        rng = random.Random(2026)  # Fixed seed: correct options land in the same shuffled spot on every run.
        for course in Course.objects.filter(title__in=ASSESSMENTS).select_related("instructor"):
            spec = ASSESSMENTS[course.title]
            first_module = course.modules.order_by("order").first()
            last_lesson = first_module.lessons.order_by("order").last() if first_module else None
            plan = [
                (Quiz.Kind.QUIZ, f"Quick check: {first_module.title}" if first_module else "Quick check",
                 None, last_lesson, spec["quiz"]),
                (Quiz.Kind.TEST, f"Final test: {course.title}", FINAL_TEST_MINUTES, None, spec["test"]),
            ]
            for kind, title, minutes, lesson, questions in plan:
                if course.quizzes.filter(kind=kind).exists():
                    continue
                quiz = Quiz.objects.create(
                    course=course, lesson=lesson, title=title[:160], kind=kind,
                    time_limit_minutes=minutes, created_by=course.instructor,
                )
                for order, spec_q in enumerate(questions, start=1):
                    self.create_question(quiz, order, spec_q, rng)

    @staticmethod
    def create_question(quiz, order, spec, rng):
        qtype, prompt = spec[0], spec[1]
        question = Question.objects.create(quiz=quiz, type=qtype, prompt=prompt, explanation=spec[-1], order=order)
        if qtype == Question.Type.MULTIPLE_CHOICE:
            options = [(text, i == spec[3]) for i, text in enumerate(spec[2])]
            rng.shuffle(options)
        elif qtype == Question.Type.TRUE_FALSE:
            options = [("True", spec[2] is True), ("False", spec[2] is False)]
        else:
            options = [(text, True) for text in spec[2]]
        Answer.objects.bulk_create(Answer(question=question, text=text, is_correct=ok) for text, ok in options)

    def seed_student_attempts(self, student):
        """Graded attempts for the demo student: top marks on the finished course, one slip on
        its test, and a first try at the in-progress course's quiz."""
        if QuizAttempt.objects.filter(student=student).exists():
            return
        now = timezone.now()
        plan = [
            ("Introduction to UI/UX Design", Quiz.Kind.QUIZ, 0, 6),
            ("Introduction to UI/UX Design", Quiz.Kind.TEST, 1, 2),
            ("Python Programming from Scratch", Quiz.Kind.QUIZ, 1, 1),
        ]
        for course_title, kind, wrong, days_ago in plan:
            quiz = Quiz.objects.filter(course__title=course_title, kind=kind).first()
            if not quiz or not Enrollment.objects.filter(student=student, course=quiz.course).exists():
                continue
            responses = {}
            for i, q in enumerate(quiz.questions.prefetch_related("answers")):
                right = next(a for a in q.answers.all() if a.is_correct)
                if i < wrong:  # Answer the first `wrong` questions incorrectly.
                    other = next((a for a in q.answers.all() if not a.is_correct), None)
                    responses[str(q.id)] = other.id if other else "not sure"
                else:
                    responses[str(q.id)] = right.text if q.type == Question.Type.SHORT_ANSWER else right.id
            score, max_score, results = grade_attempt(quiz, responses)
            attempt = QuizAttempt.objects.create(
                student=student, quiz=quiz, score=score, max_score=max_score, results=results,
                submitted_at=now - timedelta(days=days_ago),
            )
            QuizAttempt.objects.filter(pk=attempt.pk).update(started_at=attempt.submitted_at - timedelta(minutes=8))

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
