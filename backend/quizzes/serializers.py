from django.db import transaction
from rest_framework import serializers

from .models import Answer, Question, Quiz, QuizAttempt


class AnswerPublicSerializer(serializers.ModelSerializer):
    """Never exposes is_correct to quiz takers."""

    class Meta:
        model = Answer
        fields = ["id", "text"]


class AnswerWriteSerializer(serializers.ModelSerializer):
    # Writable so an edit can say which existing option it is changing.
    id = serializers.IntegerField(required=False)

    class Meta:
        model = Answer
        fields = ["id", "text", "is_correct"]


class QuestionPublicSerializer(serializers.ModelSerializer):
    answers = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = ["id", "type", "prompt", "points", "order", "answers"]

    def get_answers(self, obj):
        if obj.type == Question.Type.SHORT_ANSWER:
            return []
        return AnswerPublicSerializer(obj.answers.all(), many=True).data


class QuestionWriteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    answers = AnswerWriteSerializer(many=True)

    class Meta:
        model = Question
        fields = ["id", "type", "prompt", "explanation", "points", "order", "answers"]

    def validate(self, attrs):
        answers = attrs.get("answers", [])
        qtype = attrs.get("type", Question.Type.MULTIPLE_CHOICE)
        correct = sum(1 for a in answers if a.get("is_correct"))
        if any(not a.get("text", "").strip() for a in answers):
            raise serializers.ValidationError("Answer options can't be empty.")
        if not correct:
            raise serializers.ValidationError("Each question needs at least one correct answer.")
        if qtype == Question.Type.MULTIPLE_CHOICE:
            if len(answers) < 2:
                raise serializers.ValidationError("Multiple-choice questions need at least two options.")
            if correct > 1:
                raise serializers.ValidationError("Multiple-choice questions take exactly one correct option.")
        if qtype == Question.Type.TRUE_FALSE and (len(answers) != 2 or correct != 1):
            raise serializers.ValidationError("True/false questions need the options True and False, with one marked correct.")
        if qtype == Question.Type.SHORT_ANSWER and correct != len(answers):
            raise serializers.ValidationError("Every answer listed for a short-answer question is an accepted answer.")
        return attrs


class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionPublicSerializer(many=True, read_only=True)
    question_count = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = [
            "id", "course", "lesson", "title", "kind", "time_limit_minutes", "question_count", "questions", "created_at",
        ]
        read_only_fields = ["created_at"]

    def get_question_count(self, obj):
        return obj.questions.count()

    def to_representation(self, obj):
        data = super().to_representation(obj)
        request = self.context.get("request")
        data["locked"] = not obj.course.is_unlocked_for(request.user if request else None)
        if data["locked"]:
            data["questions"] = []
        return data


class QuizWriteSerializer(serializers.ModelSerializer):
    """Create or edit a quiz with its questions and answers in one request. Used by the
    tutor's quiz editor, so unlike QuizSerializer it includes which answers are correct."""

    questions = QuestionWriteSerializer(many=True)

    class Meta:
        model = Quiz
        fields = ["id", "course", "lesson", "title", "kind", "time_limit_minutes", "questions"]

    def validate(self, attrs):
        course = attrs.get("course", getattr(self.instance, "course", None))
        if self.instance and "course" in attrs and attrs["course"] != self.instance.course:
            raise serializers.ValidationError({"course": "A quiz can't be moved to another course."})
        lesson = attrs.get("lesson")
        if lesson and lesson.module.course_id != course.id:
            raise serializers.ValidationError({"lesson": "Pick a lesson from this quiz's course."})
        if "questions" in attrs and not attrs["questions"]:
            raise serializers.ValidationError({"questions": "Add at least one question."})
        return attrs

    def create(self, validated_data):
        questions = validated_data.pop("questions")
        quiz = Quiz.objects.create(**validated_data)
        self._save_questions(quiz, questions)
        return quiz

    @transaction.atomic
    def update(self, instance, validated_data):
        questions = validated_data.pop("questions", None)
        instance = super().update(instance, validated_data)
        if questions is not None:
            self._save_questions(instance, questions)
        return instance

    @staticmethod
    def _save_questions(quiz, questions):
        """Update questions and answers that carry an id, create the rest and delete any left out.
        Keeping ids stable means past attempts still line up with the questions they answered."""
        existing = {q.id: q for q in quiz.questions.prefetch_related("answers")}
        kept = set()
        for i, data in enumerate(questions):
            answers = data.pop("answers")
            data["order"] = i
            question = existing.get(data.pop("id", None))
            if question:
                for field, value in data.items():
                    setattr(question, field, value)
                question.save()
            else:
                question = Question.objects.create(quiz=quiz, **data)
            kept.add(question.id)

            old = {a.id: a for a in question.answers.all()} if question.id in existing else {}
            kept_answers = set()
            for a in answers:
                answer = old.get(a.pop("id", None))
                if answer:
                    answer.text, answer.is_correct = a["text"], a.get("is_correct", False)
                    answer.save()
                else:
                    answer = Answer.objects.create(question=question, **a)
                kept_answers.add(answer.id)
            question.answers.exclude(id__in=kept_answers).delete()
        quiz.questions.exclude(id__in=kept).delete()


class QuizAttemptSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source="quiz.title", read_only=True)
    quiz_kind = serializers.CharField(source="quiz.kind", read_only=True)
    percent = serializers.SerializerMethodField()

    class Meta:
        model = QuizAttempt
        fields = ["id", "quiz", "quiz_title", "quiz_kind", "started_at", "submitted_at", "score", "max_score", "percent", "results"]

    def get_percent(self, obj):
        return round(obj.score / obj.max_score * 100) if obj.max_score else 0
