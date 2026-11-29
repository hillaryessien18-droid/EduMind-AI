from django.urls import reverse
from rest_framework.test import APITestCase

from accounts.models import User
from courses.models import Course, Enrollment

from .models import Answer, Question, Quiz


class QuizScoringTests(APITestCase):
    def setUp(self):
        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        self.student = User.objects.create_user(email="s@example.com", password="x")
        self.course = Course.objects.create(title="C", instructor=self.tutor, status="published")
        self.quiz = Quiz.objects.create(course=self.course, title="Q", created_by=self.tutor)
        self.mcq = Question.objects.create(quiz=self.quiz, type="mcq", prompt="2+2?", points=2)
        self.right = Answer.objects.create(question=self.mcq, text="4", is_correct=True)
        self.wrong = Answer.objects.create(question=self.mcq, text="5")
        self.short = Question.objects.create(quiz=self.quiz, type="short", prompt="Capital of Nigeria?")
        Answer.objects.create(question=self.short, text="Abuja", is_correct=True)

    def test_questions_are_locked_until_enrolled(self):
        self.client.force_authenticate(self.student)
        res = self.client.get(reverse("quiz-detail", args=[self.quiz.id]))
        self.assertTrue(res.data["locked"])
        self.assertEqual(res.data["questions"], [])

    def test_dashboard_lists_quizzes_and_tests_per_enrolled_course(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        test = Quiz.objects.create(course=self.course, title="Final test", kind="test", created_by=self.tutor)
        self.client.force_authenticate(self.student)
        self.client.post(
            reverse("quiz-submit", args=[self.quiz.id]), {"responses": {str(self.mcq.id): self.right.id}}, format="json",
        )
        course = self.client.get(reverse("dashboard")).data["courses"][0]
        self.assertIsNone(course["certificate"])
        by_id = {a["id"]: a for a in course["assessments"]}
        self.assertEqual((by_id[self.quiz.id]["kind"], by_id[self.quiz.id]["attempts"]), ("quiz", 1))
        self.assertEqual(by_id[self.quiz.id]["best_percent"], 67)
        self.assertEqual((by_id[test.id]["kind"], by_id[test.id]["attempts"], by_id[test.id]["best_percent"]), ("test", 0, None))

    def test_questions_do_not_leak_correct_answers(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        self.client.force_authenticate(self.student)
        res = self.client.get(reverse("quiz-detail", args=[self.quiz.id]))
        self.assertNotIn("is_correct", str(res.data))
        self.assertEqual(res.data["questions"][1]["answers"], [])

    def test_must_be_enrolled_to_submit(self):
        self.client.force_authenticate(self.student)
        res = self.client.post(reverse("quiz-submit", args=[self.quiz.id]), {"responses": {}}, format="json")
        self.assertEqual(res.status_code, 403)

    def test_deterministic_scoring(self):
        Enrollment.objects.create(student=self.student, course=self.course)
        self.client.force_authenticate(self.student)
        res = self.client.post(
            reverse("quiz-submit", args=[self.quiz.id]),
            {"responses": {str(self.mcq.id): self.right.id, str(self.short.id): "  abuja "}},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual((res.data["score"], res.data["max_score"], res.data["percent"]), (3, 3, 100))

        res = self.client.post(
            reverse("quiz-submit", args=[self.quiz.id]),
            {"responses": {str(self.mcq.id): self.wrong.id, str(self.short.id): "Lagos"}},
            format="json",
        )
        self.assertEqual(res.data["score"], 0)

    def payload(self, **overrides):
        return {
            "course": self.course.id, "title": "Module test", "kind": "test", "time_limit_minutes": 10,
            "questions": [
                {"type": "mcq", "prompt": "3+3?", "points": 1, "answers": [
                    {"text": "6", "is_correct": True}, {"text": "7", "is_correct": False}]},
                {"type": "tf", "prompt": "The sky is green.", "points": 1, "answers": [
                    {"text": "True", "is_correct": False}, {"text": "False", "is_correct": True}]},
            ],
            **overrides,
        }

    def test_tutor_creates_and_edits_quiz_in_place(self):
        self.client.force_authenticate(self.tutor)
        res = self.client.post(reverse("quiz-list"), self.payload(), format="json")
        self.assertEqual(res.status_code, 201)
        quiz_id = res.data["id"]

        data = self.client.get(reverse("quiz-edit", args=[quiz_id])).data
        self.assertTrue(data["questions"][0]["answers"][0]["is_correct"])  # The editor sees correct answers.

        # Edit the first question's wording and options, drop the second, add a short answer.
        first = data["questions"][0]
        first["prompt"] = "Three plus three?"
        first["answers"][1]["text"] = "9"
        data["title"] = "Renamed test"
        data["questions"] = [first, {"type": "short", "prompt": "Capital of France?", "points": 2,
                                     "answers": [{"text": "Paris", "is_correct": True}]}]
        res = self.client.put(reverse("quiz-detail", args=[quiz_id]), data, format="json")
        self.assertEqual(res.status_code, 200, res.data)

        quiz = Quiz.objects.get(id=quiz_id)
        self.assertEqual(quiz.title, "Renamed test")
        prompts = list(quiz.questions.values_list("prompt", flat=True))
        self.assertEqual(prompts, ["Three plus three?", "Capital of France?"])
        self.assertEqual(quiz.questions.first().id, first["id"])  # Same question, edited in place.
        self.assertEqual(sorted(quiz.questions.first().answers.values_list("text", flat=True)), ["6", "9"])

    def test_quiz_editor_validation(self):
        self.client.force_authenticate(self.tutor)
        bad_mcq = self.payload(questions=[{"type": "mcq", "prompt": "?", "answers": [
            {"text": "a", "is_correct": True}, {"text": "b", "is_correct": True}]}])
        self.assertEqual(self.client.post(reverse("quiz-list"), bad_mcq, format="json").status_code, 400)
        self.assertEqual(self.client.post(reverse("quiz-list"), self.payload(questions=[]), format="json").status_code, 400)
        other_course = Course.objects.create(title="Other", instructor=self.tutor)
        from courses.models import Lesson, Module
        lesson = Lesson.objects.create(module=Module.objects.create(course=other_course, title="M"), title="L")
        res = self.client.post(reverse("quiz-list"), self.payload(lesson=lesson.id), format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("lesson", res.data)

    def test_only_the_course_author_can_edit(self):
        other_tutor = User.objects.create_user(email="t2@example.com", password="x", role="tutor")
        self.client.force_authenticate(other_tutor)
        self.assertEqual(self.client.get(reverse("quiz-edit", args=[self.quiz.id])).status_code, 404)
        self.assertEqual(self.client.post(reverse("quiz-list"), self.payload(), format="json").status_code, 403)
        self.client.force_authenticate(self.student)
        self.assertEqual(self.client.get(reverse("quiz-edit", args=[self.quiz.id])).status_code, 403)

    def test_attempts_are_private(self):
        other = User.objects.create_user(email="o@example.com", password="x")
        Enrollment.objects.create(student=self.student, course=self.course)
        self.client.force_authenticate(self.student)
        self.client.post(reverse("quiz-submit", args=[self.quiz.id]), {"responses": {}}, format="json")
        self.client.force_authenticate(other)
        self.assertEqual(self.client.get(reverse("quiz-attempt-list")).data["count"], 0)
