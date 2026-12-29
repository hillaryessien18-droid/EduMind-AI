"""Create demo tutors, categories and published courses so the course manager isn't empty.

Usage: python manage.py seed_demo
Demo accounts use the password given by --password (default: EduMind-demo-2026); with
--no-login they can't sign in at all (for a public site, where that password is known).
Safe to re-run: existing courses only get missing photos, schedules and outlines filled in.
Also creates fictional demo learners (who can't sign in) enrolled across the courses, a quiz and a
timed final test for every course, and gives the demo student one finished course with its
certificate and a few graded attempts so every feature has something to show.
Every demo study session gets a handout (PDF) and a practice worksheet (Word) to download;
a file that has gone missing from local disk (e.g. after a redeploy) is rebuilt.
"""
import random
import re
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.core.files import File
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import StudentProfile, TutorProfile, User
from courses.demo_content import COURSES
from courses.demo_content.assessments import ASSESSMENTS
from courses.demo_content.more_videos import MORE_VIDEOS
from courses.demo_content.tools import TOOLS
from courses.demo_content.topic_quizzes import FINAL_TEST_EXTRA, TOPIC_QUIZZES
from courses.demo_content.tutors import TUTORS
from courses.demo_content.videos import VIDEOS
from courses.models import Category, Certificate, Course, Enrollment, Lesson, LessonProgress, LessonResource, Module
from courses.session_files import SESSION_FILES, file_stem
from courses.youtube import watch_url
from edumind.storage import PRIVATE_PREFIX, PrivateFileSystemStorage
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
        parser.add_argument("--no-login", action="store_true", help="Demo accounts get no usable password.")

    @transaction.atomic
    def handle(self, *args, password, no_login=False, **options):
        self.no_login = no_login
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
                self.set_password(tutor, password)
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
            self.set_password(student, password)
            student.save()
            StudentProfile.objects.create(user=student)
        self.seed_videos()
        self.seed_tools()
        self.seed_session_files()
        self.seed_learners()
        self.seed_assessments()
        self.seed_student_progress(student)
        self.seed_student_attempts(student)
        login = "Demo accounts can't sign in." if no_login else f"Demo password: {password}"
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(COURSES)} courses. {login}"))

    def set_password(self, user, password):
        if self.no_login:
            user.set_unusable_password()
        else:
            user.set_password(password)

    def seed_session_files(self):
        """A handout and a worksheet for every demo study session. Sessions keep files their tutor
        added; a demo file whose local copy is gone (Render's disk resets on deploy) is rebuilt."""
        local = PrivateFileSystemStorage()
        lessons = (Lesson.objects.filter(module__course__title__in=[c["title"] for c in COURSES])
                   .select_related("module__course__instructor").prefetch_related("resources"))
        made = 0
        for lesson in lessons:
            existing = {r.file_name: r for r in lesson.resources.all()}
            for order, (title, suffix, build) in enumerate(SESSION_FILES, start=1):
                name = f"{file_stem(lesson)}-{suffix}"
                resource = existing.get(name)
                if resource and (resource.file.name.startswith(PRIVATE_PREFIX) or local.exists(resource.file.name)):
                    continue
                data = build(lesson)
                if resource is None:
                    resource = LessonResource(lesson=lesson, title=title, file_name=name, order=order,
                                              uploaded_by=lesson.module.course.instructor)
                resource.file_size = len(data)
                resource.file.save(name, ContentFile(data), save=False)
                resource.save()
                made += 1
        if made:
            self.stdout.write(f"Built {made} session files.")

    def seed_videos(self):
        """A YouTube video for each demo lesson, plus further videos listed under it. Lessons
        that already have a video (or further videos) keep theirs."""
        lessons = Lesson.objects.filter(module__course__title__in=VIDEOS, video_url="").select_related("module__course")
        for lesson in lessons:
            vid = VIDEOS[lesson.module.course.title].get(lesson.title)
            if vid:
                lesson.video_url = watch_url(vid)
                lesson.save(update_fields=["video_url"])
        # Further videos on each lesson's subject. Lessons that already list some keep theirs.
        for lesson in Lesson.objects.filter(module__course__title__in=MORE_VIDEOS, more_videos=[]).select_related("module__course"):
            if more := MORE_VIDEOS[lesson.module.course.title].get(lesson.title):
                lesson.more_videos = [{"id": vid, "title": title, "channel": channel} for vid, title, channel in more]
                lesson.save(update_fields=["more_videos"])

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
        self.seed_topic_quizzes(rng)

    def seed_topic_quizzes(self, rng):
        """A quiz on every later topic (attached to its last lesson) and extra final-test questions
        on those topics. Quizzes are matched by title, so re-running adds nothing twice."""
        for course in Course.objects.filter(title__in=TOPIC_QUIZZES).select_related("instructor"):
            for module in course.modules.filter(title__in=TOPIC_QUIZZES[course.title]).prefetch_related("lessons"):
                title = f"Quick check: {module.title}"[:160]
                if course.quizzes.filter(title=title).exists():
                    continue
                quiz = Quiz.objects.create(course=course, lesson=module.lessons.last(), title=title,
                                           kind=Quiz.Kind.QUIZ, created_by=course.instructor)
                for order, spec_q in enumerate(TOPIC_QUIZZES[course.title][module.title], start=1):
                    self.create_question(quiz, order, spec_q, rng)
            test = course.quizzes.filter(kind=Quiz.Kind.TEST, title=f"Final test: {course.title}"[:160]).first()
            if not test:
                continue
            have = set(test.questions.values_list("prompt", flat=True))
            missing = [q for q in FINAL_TEST_EXTRA.get(course.title, []) if q[1] not in have]
            for n, spec_q in enumerate(missing, start=len(have) + 1):
                self.create_question(test, n, spec_q, rng)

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
        """Graded attempts for the demo student: every quiz of the finished course passed (one slip
        on its final test, which completes the course), and a first try at the in-progress course's quiz."""
        if QuizAttempt.objects.filter(student=student).exists():
            return
        now = timezone.now()
        finished = list(Quiz.objects.filter(course__title="Introduction to UI/UX Design").order_by("kind", "id"))
        started = Quiz.objects.filter(course__title="Python Programming from Scratch", kind=Quiz.Kind.QUIZ).order_by("id").first()
        plan = [(q, 1 if q.kind == Quiz.Kind.TEST else 0, 8 - n) for n, q in enumerate(finished)] + [(started, 1, 1)]
        for quiz, wrong, days_ago in plan:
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
        for course in {q.course for q in finished}:
            Certificate.issue_if_complete(student, course)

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
