from unittest.mock import patch

import cloudinary
from django.core.files.base import ContentFile
from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from accounts.models import TutorProfile, User
from edumind.storage import CloudinaryMediaStorage
from payments.models import Payment

from . import youtube
from .models import Category, Certificate, Course, Enrollment, Lesson, Module


class CourseTests(APITestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        self.other_tutor = User.objects.create_user(email="t2@example.com", password="x", role="tutor")
        self.student = User.objects.create_user(email="s@example.com", password="x", email_verified=True)
        self.cat = Category.objects.create(name="Design")
        self.published = Course.objects.create(
            title="Pub", instructor=self.tutor, status="published", category=self.cat, price=50, original_price=100
        )
        self.draft = Course.objects.create(title="Draft", instructor=self.tutor)
        module = Module.objects.create(course=self.published, title="M1")
        self.lesson = Lesson.objects.create(module=module, title="L1")

    def test_student_sees_only_published(self):
        self.client.force_authenticate(self.student)
        res = self.client.get(reverse("course-list"))
        titles = [c["title"] for c in res.data["results"]]
        self.assertEqual(titles, ["Pub"])
        self.assertEqual(res.data["results"][0]["discount_percent"], 50)

    def test_visitor_sees_teaser_of_published_courses_only(self):
        res = self.client.get(reverse("catalog"))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["total_courses"], 1)
        self.assertEqual([c["title"] for c in res.data["results"]], ["Pub"])
        self.assertNotIn("description", res.data["results"][0])
        self.assertNotIn("modules", res.data["results"][0])

    def test_visitor_cannot_use_private_course_api(self):
        self.assertEqual(self.client.get(reverse("course-list")).status_code, 401)
        self.assertEqual(self.client.get(reverse("course-detail", args=[self.published.id])).status_code, 401)

    def test_student_cannot_create_course(self):
        self.client.force_authenticate(self.student)
        res = self.client.post(reverse("course-list"), {"title": "Nope"})
        self.assertEqual(res.status_code, 403)

    def test_tutor_creates_course_as_instructor(self):
        self.client.force_authenticate(self.tutor)
        res = self.client.post(reverse("course-list"), {"title": "New", "price": "10.00"})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(Course.objects.get(title="New").instructor, self.tutor)

    def test_tutor_cannot_edit_someone_elses_course(self):
        self.client.force_authenticate(self.other_tutor)
        res = self.client.patch(reverse("course-detail", args=[self.published.id]), {"title": "Hacked"})
        self.assertEqual(res.status_code, 403)

    def test_search_and_category_filter(self):
        self.client.force_authenticate(self.tutor)
        res = self.client.get(reverse("course-list"), {"search": "draft"})
        self.assertEqual([c["title"] for c in res.data["results"]], ["Draft"])
        res = self.client.get(reverse("course-list"), {"category": "design"})
        self.assertEqual([c["title"] for c in res.data["results"]], ["Pub"])

    def test_enroll_and_complete_lesson_updates_dashboard(self):
        Payment.objects.create(
            student=self.student, course=self.published, course_title="Pub", provider="paypal",
            amount=50, currency="USD", status=Payment.Status.SUCCESSFUL,
        )
        self.client.force_authenticate(self.student)
        self.assertEqual(self.client.post(reverse("course-enroll", args=[self.published.id])).status_code, 201)
        self.client.post(reverse("lesson-complete", args=[self.lesson.id]), {"time_spent_seconds": 600})
        dash = self.client.get(reverse("dashboard")).data
        self.assertEqual(dash["stats"]["enrolled_courses"], 1)
        self.assertEqual(dash["stats"]["completed_lessons"], 1)
        self.assertEqual(dash["stats"]["learning_minutes"], 10)
        self.assertEqual(dash["stats"]["streak_days"], 1)
        self.assertEqual(dash["courses"][0]["percent"], 100)

    def test_cannot_complete_lesson_without_enrollment(self):
        self.client.force_authenticate(self.student)
        res = self.client.post(reverse("lesson-complete", args=[self.lesson.id]))
        self.assertEqual(res.status_code, 403)
        self.assertFalse(Enrollment.objects.exists())


class CertificateAndTutorTests(APITestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor", first_name="Tia", last_name="Tutor")
        TutorProfile.objects.create(user=self.tutor, expertise="Design", bio="Teaches design.")
        self.student = User.objects.create_user(email="s@example.com", password="x", first_name="Sam", last_name="Student")
        self.course = Course.objects.create(title="Pub", instructor=self.tutor, status="published", class_hours=10, duration_weeks=4)
        module = Module.objects.create(course=self.course, title="M1")
        self.lessons = [Lesson.objects.create(module=module, title=f"L{i}", order=i) for i in range(2)]
        Enrollment.objects.create(student=self.student, course=self.course)

    def complete(self, lesson):
        return self.client.post(reverse("lesson-complete", args=[lesson.id])).data

    def test_certificate_issued_only_after_last_lesson(self):
        self.client.force_authenticate(self.student)
        self.assertIsNone(self.complete(self.lessons[0])["certificate"])
        code = self.complete(self.lessons[1])["certificate"]
        self.assertTrue(code.startswith("EDM-"))
        # Completing again returns the same certificate rather than issuing another.
        self.assertEqual(self.complete(self.lessons[1])["certificate"], code)
        self.assertEqual(Certificate.objects.count(), 1)
        cert = Certificate.objects.get()
        self.assertEqual((cert.student_name, cert.course_title, cert.instructor_name, cert.class_hours), ("Sam Student", "Pub", "Tia Tutor", 10))
        detail = self.client.get(reverse("course-detail", args=[self.course.id])).data
        self.assertEqual(detail["certificate"], code)
        self.assertEqual([c["code"] for c in self.client.get(reverse("certificate-list")).data], [code])

    def test_anyone_can_verify_a_certificate_by_code(self):
        cert = Certificate.objects.create(student=self.student, course=self.course, student_name="Sam Student",
                                          course_title="Pub", instructor_name="Tia Tutor")
        res = self.client.get(reverse("certificate-verify", args=[cert.code.lower()]))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["student_name"], "Sam Student")
        self.assertEqual(self.client.get(reverse("certificate-verify", args=["EDM-NOPE"])).status_code, 404)

    def test_certificate_list_is_private(self):
        self.assertEqual(self.client.get(reverse("certificate-list")).status_code, 401)

    def test_course_page_shows_tutor_profile_and_students_taught(self):
        other = Course.objects.create(title="Other", instructor=self.tutor, status="published")
        second = User.objects.create_user(email="s2@example.com", password="x")
        Enrollment.objects.create(student=second, course=other)
        Enrollment.objects.create(student=self.student, course=other)  # same student twice counts once
        self.client.force_authenticate(self.student)
        tutor = self.client.get(reverse("course-detail", args=[self.course.id])).data["instructor"]
        self.assertEqual(tutor["expertise"], "Design")
        self.assertEqual(tutor["bio"], "Teaches design.")
        self.assertEqual(tutor["course_count"], 2)
        self.assertEqual(tutor["student_count"], 2)

    def test_tutor_dashboard_shows_students_taught(self):
        self.client.force_authenticate(self.tutor)
        self.assertEqual(self.client.get(reverse("dashboard")).data["teaching"], {"courses": 1, "students": 1})
        self.client.force_authenticate(self.student)
        self.assertIsNone(self.client.get(reverse("dashboard")).data["teaching"])


class LessonAccessTests(APITestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        self.student = User.objects.create_user(email="s@example.com", password="x", email_verified=True)
        self.course = Course.objects.create(title="Paid", instructor=self.tutor, status="published", price=80)
        module = Module.objects.create(course=self.course, title="M1")
        self.lesson = Lesson.objects.create(module=module, title="L1", content="Secret sauce")

    def lesson_data(self, user):
        self.client.force_authenticate(user)
        return self.client.get(reverse("course-detail", args=[self.course.id])).data["modules"][0]["lessons"][0]

    def test_outline_is_visible_but_content_locked_until_enrolled(self):
        data = self.lesson_data(self.student)
        self.assertEqual((data["title"], data["content"], data["locked"]), ("L1", "", True))
        self.client.force_authenticate(self.student)
        direct = self.client.get(reverse("lesson-detail", args=[self.lesson.id])).data
        self.assertEqual(direct["content"], "")

    def test_enrolled_student_and_author_see_content(self):
        self.assertEqual(self.lesson_data(self.tutor)["content"], "Secret sauce")
        Enrollment.objects.create(student=self.student, course=self.course)
        data = self.lesson_data(self.student)
        self.assertEqual((data["content"], data["locked"]), ("Secret sauce", False))

    def test_lesson_video_is_hidden_until_enrolled(self):
        self.lesson.video_url = "https://www.youtube.com/watch?v=kPPFNrlN3zo"
        self.lesson.save()
        data = self.lesson_data(self.student)
        self.assertEqual((data["video_url"], data["video_id"]), ("", None))
        Enrollment.objects.create(student=self.student, course=self.course)
        self.assertEqual(self.lesson_data(self.student)["video_id"], "kPPFNrlN3zo")

    def test_tutor_can_add_only_youtube_videos(self):
        self.client.force_authenticate(self.tutor)
        url = reverse("lesson-detail", args=[self.lesson.id])
        res = self.client.patch(url, {"video_url": "https://youtu.be/kPPFNrlN3zo?si=abc"})
        self.assertEqual(res.status_code, 200)
        # Share links are stored in one canonical form.
        self.assertEqual(res.data["video_url"], "https://www.youtube.com/watch?v=kPPFNrlN3zo")
        res = self.client.patch(url, {"video_url": "https://evil.example.com/embed/kPPFNrlN3zo"})
        self.assertEqual(res.status_code, 400)


class StudyToolsTests(APITestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        self.student = User.objects.create_user(email="s@example.com", password="x", email_verified=True)
        self.course = Course.objects.create(title="Paid Python", instructor=self.tutor, status="published", price=80)
        self.module = Module.objects.create(
            course=self.course, title="Basics",
            tools=[{"name": "Python", "url": "https://www.python.org/downloads/", "description": "Interpreter"}],
        )
        self.lesson = Lesson.objects.create(
            module=self.module, title="Hello, Ọlá", content="Intro:\n- one\n- two\n\n```\n- not a list\n```",
            video_url="https://www.youtube.com/watch?v=kPPFNrlN3zo",
        )

    def download(self, user, name, pk):
        self.client.force_authenticate(user)
        return self.client.get(reverse(name, args=[pk]))

    def test_enrolled_student_downloads_lesson_and_course_pdfs(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        for name, pk, filename in (("lesson-notes", self.lesson.id, "hello-ola-notes.pdf"),
                                   ("course-notes", self.course.id, "paid-python-notes.pdf")):
            res = self.download(self.student, name, pk)
            self.assertEqual(res.status_code, 200, name)
            self.assertEqual(res["Content-Type"], "application/pdf")
            self.assertIn(f'filename="{filename}"', res["Content-Disposition"])
            self.assertTrue(res.content.startswith(b"%PDF"))

    def test_notes_are_locked_until_enrolled(self):
        self.assertEqual(self.download(self.student, "lesson-notes", self.lesson.id).status_code, 403)
        self.assertEqual(self.download(self.student, "course-notes", self.course.id).status_code, 403)
        self.assertEqual(self.download(self.tutor, "course-notes", self.course.id).status_code, 200)

    def test_tools_are_listed_with_the_outline(self):
        self.client.force_authenticate(self.student)
        module = self.client.get(reverse("course-detail", args=[self.course.id])).data["modules"][0]
        self.assertEqual(module["tools"][0]["name"], "Python")

    def test_tutor_tools_must_be_secure_links(self):
        self.client.force_authenticate(self.tutor)
        url = reverse("module-detail", args=[self.module.id])
        bad = self.client.patch(url, {"tools": [{"name": "X", "url": "http://example.com"}]}, format="json")
        self.assertEqual(bad.status_code, 400)
        ok = self.client.patch(url, {"tools": [{"name": "Git", "url": "https://git-scm.com/downloads"}]}, format="json")
        self.assertEqual((ok.status_code, ok.data["tools"][0]["description"]), (200, ""))

    def test_markdown_lists_and_unsafe_html(self):
        from .notes_pdf import to_html

        html = to_html("Intro:\n- one\n\n```\nx\n- not a list\n```\n<img src='http://internal/'>")
        self.assertIn("<ul>", html)
        self.assertIn("- not a list", html)  # Code blocks are left alone.
        self.assertNotIn("<img", html)

    def test_every_demo_topic_has_tools(self):
        from courses.demo_content import COURSES
        from courses.demo_content.tools import TOOLS

        for spec in COURSES:
            for module_title, _ in spec["modules"]:
                tools = TOOLS[spec["title"]][module_title]
                self.assertTrue(tools and all(t["url"].startswith("https://") for t in tools), module_title)


class YouTubeLinkTests(SimpleTestCase):
    def test_parses_common_link_shapes(self):
        for url in (
            "https://www.youtube.com/watch?v=kPPFNrlN3zo&t=42s", "https://youtu.be/kPPFNrlN3zo",
            "https://www.youtube.com/embed/kPPFNrlN3zo", "https://youtube.com/shorts/kPPFNrlN3zo",
            "https://m.youtube.com/watch?v=kPPFNrlN3zo", "www.youtube.com/watch?v=kPPFNrlN3zo", "kPPFNrlN3zo",
        ):
            self.assertEqual(youtube.video_id(url), "kPPFNrlN3zo", url)

    def test_rejects_other_sites_and_bad_ids(self):
        for url in ("https://vimeo.com/123", "https://youtube.com.evil.com/watch?v=kPPFNrlN3zo",
                    "https://www.youtube.com/watch?v=short", "https://www.youtube.com/", ""):
            self.assertIsNone(youtube.video_id(url), url)

    def test_every_demo_lesson_has_a_video(self):
        from courses.demo_content import COURSES
        from courses.demo_content.videos import VIDEOS

        for spec in COURSES:
            for _, lessons in spec["modules"]:
                for title, *_ in lessons:
                    self.assertIsNotNone(youtube.video_id(VIDEOS[spec["title"]].get(title, "")), title)


class CloudinaryStorageTests(SimpleTestCase):
    def setUp(self):
        cloudinary.config(cloud_name="demo-cloud", api_key="k", api_secret="s")

    @patch("cloudinary.uploader.upload")
    def test_saves_images_under_a_unique_short_name(self, upload):
        upload.return_value = {"secure_url": "https://res.cloudinary.com/demo-cloud/image/upload/v17/edumind/course_thumbnails/x.jpg"}
        name = CloudinaryMediaStorage().save("course_thumbnails/" + "a" * 90 + ".jpg", ContentFile(b"img"))
        self.assertEqual(name, "image/upload/v17/edumind/course_thumbnails/x.jpg")
        kwargs = upload.call_args.kwargs
        self.assertEqual(kwargs["resource_type"], "image")
        self.assertRegex(kwargs["public_id"], r"^edumind/course_thumbnails/a{24}-[0-9a-f]{8}$")

    @patch("cloudinary.uploader.upload")
    def test_pdfs_are_raw_files_with_their_extension(self, upload):
        upload.return_value = {"secure_url": "https://res.cloudinary.com/demo-cloud/raw/upload/v1/edumind/payment_proofs/r.pdf"}
        CloudinaryMediaStorage().save("payment_proofs/receipt.pdf", ContentFile(b"%PDF"))
        self.assertEqual(upload.call_args.kwargs["resource_type"], "raw")
        self.assertTrue(upload.call_args.kwargs["public_id"].endswith(".pdf"))

    def test_image_urls_are_optimised(self):
        url = CloudinaryMediaStorage().url("image/upload/v17/edumind/avatars/a.jpg")
        self.assertEqual(url, "https://res.cloudinary.com/demo-cloud/image/upload/f_auto,q_auto/v17/edumind/avatars/a.jpg")

    @patch("cloudinary.uploader.destroy")
    def test_delete_uses_public_id(self, destroy):
        CloudinaryMediaStorage().delete("image/upload/v17/edumind/avatars/a.jpg")
        destroy.assert_called_once_with("edumind/avatars/a", resource_type="image", invalidate=True)


class SeedAssessmentsTests(APITestCase):
    def test_every_demo_course_gets_a_gradable_quiz_and_timed_test_once(self):
        from courses.demo_content.assessments import ASSESSMENTS
        from courses.management.commands.seed_demo import Command
        from quizzes.grading import grade_attempt
        from quizzes.models import Quiz

        tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        course = Course.objects.create(title="Python Programming from Scratch", instructor=tutor, status="published")
        Lesson.objects.create(module=Module.objects.create(course=course, title="Python Basics", order=1), title="L1")

        Command().seed_assessments()
        Command().seed_assessments()  # Re-running doesn't duplicate.
        quiz, test = Quiz.objects.get(kind="quiz"), Quiz.objects.get(kind="test")
        self.assertEqual(quiz.title, "Quick check: Python Basics")
        self.assertEqual(quiz.lesson.title, "L1")
        self.assertEqual(test.time_limit_minutes, 15)
        from courses.demo_content.topic_quizzes import FINAL_TEST_EXTRA
        self.assertEqual(test.questions.count(), len(ASSESSMENTS[course.title]["test"]) + len(FINAL_TEST_EXTRA[course.title]))

        # Answering every question with its correct answer scores 100%.
        for q in (quiz, test):
            responses = {}
            for question in q.questions.prefetch_related("answers"):
                right = next(a for a in question.answers.all() if a.is_correct)
                responses[str(question.id)] = right.text if question.type == "short" else right.id
            score, max_score, _ = grade_attempt(q, responses)
            self.assertEqual(score, max_score)


class TopicQuizDataTests(SimpleTestCase):
    def test_every_topic_quiz_matches_a_demo_topic_and_has_a_valid_answer(self):
        from courses.demo_content import COURSES
        from courses.demo_content.assessments import ASSESSMENTS
        from courses.demo_content.topic_quizzes import FINAL_TEST_EXTRA, TOPIC_QUIZZES

        topics = {c["title"]: {m[0] for m in c["modules"]} for c in COURSES}
        for course, quizzes in TOPIC_QUIZZES.items():
            self.assertTrue(set(quizzes) <= topics[course], course)
            existing = {q[1] for q in ASSESSMENTS[course]["quiz"] + ASSESSMENTS[course]["test"]}
            new = [q for qs in quizzes.values() for q in qs] + FINAL_TEST_EXTRA[course]
            prompts = [q[1] for q in new]
            self.assertEqual(len(prompts), len(set(prompts)), course)
            self.assertFalse(existing & set(prompts), course)  # no question asked twice
            for q in new:
                if q[0] == "mcq":
                    self.assertLess(q[3], len(q[2]), q[1])
                elif q[0] == "short":
                    self.assertTrue(q[2], q[1])


class CourseCompletionTests(APITestCase):
    def setUp(self):
        from quizzes.models import Answer, Question, Quiz

        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        self.student = User.objects.create_user(email="s@example.com", password="x")
        self.course = Course.objects.create(title="Pub", instructor=self.tutor, status="published")
        module = Module.objects.create(course=self.course, title="M1")
        self.lesson = Lesson.objects.create(module=module, title="L1")
        Enrollment.objects.create(student=self.student, course=self.course)
        self.test = Quiz.objects.create(course=self.course, title="Final test", kind="test", created_by=self.tutor)
        question = Question.objects.create(quiz=self.test, type="mcq", prompt="2 + 2?", order=1)
        self.right = Answer.objects.create(question=question, text="4", is_correct=True)
        self.wrong = Answer.objects.create(question=question, text="5", is_correct=False)
        self.question = question
        self.client.force_authenticate(self.student)

    def submit(self, answer):
        url = reverse("quiz-submit", args=[self.test.id])
        return self.client.post(url, {"responses": {str(self.question.id): answer.id}}, format="json").data

    def progress(self):
        return self.client.get(reverse("course-detail", args=[self.course.id])).data["progress"]

    def test_certificate_needs_every_lesson_and_a_pass_on_the_final_test(self):
        done = self.client.post(reverse("lesson-complete", args=[self.lesson.id])).data
        self.assertIsNone(done["certificate"])  # lessons alone aren't enough while a test is pending
        self.assertEqual(self.progress()["lessons_done"], 1)
        self.assertFalse(self.progress()["complete"])

        self.assertIsNone(self.submit(self.wrong)["certificate"])  # 0% is below the pass mark
        self.assertEqual(self.progress()["tests_passed"], 0)

        code = self.submit(self.right)["certificate"]
        self.assertTrue(code.startswith("EDM-"))
        self.assertEqual(self.progress(), {
            "lessons_done": 1, "lessons_total": 1, "quizzes_passed": 0, "quizzes_total": 0,
            "tests_passed": 1, "tests_total": 1, "pass_percent": 60, "complete": True,
        })

    def test_progress_is_only_shown_to_enrolled_students(self):
        self.client.force_authenticate(self.tutor)
        self.assertIsNone(self.progress())


class MoreVideosTests(APITestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        self.course = Course.objects.create(title="Pub", instructor=self.tutor, status="published", price=50)
        self.lesson = Lesson.objects.create(
            module=Module.objects.create(course=self.course, title="M1"), title="L1",
            more_videos=[{"id": "kPPFNrlN3zo", "title": "CIA triad", "channel": "Edu"}],
        )

    def test_tutor_adds_videos_by_id_and_locked_lessons_hide_them(self):
        self.client.force_authenticate(self.tutor)
        url = reverse("lesson-detail", args=[self.lesson.id])
        bad = self.client.patch(url, {"more_videos": [{"id": "not-an-id", "title": "x"}]}, format="json")
        self.assertEqual(bad.status_code, 400)
        ok = self.client.patch(url, {"more_videos": [{"id": "dQw4w9WgXcQ", "title": "Extra"}]}, format="json")
        self.assertEqual(ok.data["more_videos"], [{"id": "dQw4w9WgXcQ", "title": "Extra", "channel": ""}])

        visitor = User.objects.create_user(email="v@example.com", password="x")
        self.client.force_authenticate(visitor)
        self.assertEqual(self.client.get(url).data["more_videos"], [])


class SessionFileTests(APITestCase):
    def test_handout_and_worksheet_pass_the_upload_checks(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        from .session_files import SESSION_FILES, key_ideas
        from .validators import validate_resource_upload

        tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        course = Course.objects.create(title="Pub", instructor=tutor)
        lesson = Lesson.objects.create(
            module=Module.objects.create(course=course, title="M1"), title="Lists, Ọlá",
            content="Intro\n\n### Key ideas\n- **Lists** keep order.\n- Sets drop `duplicates`.\n\n### Try it\nCount words.",
        )
        self.assertEqual(key_ideas(lesson.content), ["Lists keep order.", "Sets drop duplicates."])
        for _, suffix, build in SESSION_FILES:
            validate_resource_upload(SimpleUploadedFile(f"x-{suffix}", build(lesson)))  # raises if invalid
