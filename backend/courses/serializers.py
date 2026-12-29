import os

from django.conf import settings
from django.db import DatabaseError, transaction
from rest_framework import serializers
from rest_framework.exceptions import NotFound

from . import youtube
from .validators import validate_resource_upload
from .models import Category, Certificate, Course, Enrollment, Lesson, LessonProgress, LessonResource, Module


class CategorySerializer(serializers.ModelSerializer):
    course_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "color", "course_count"]
        read_only_fields = ["slug"]


class InstructorSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    display_name = serializers.CharField()


class TutorInfoSerializer(InstructorSerializer):
    """Instructor card on a course page: profile plus teaching record."""

    expertise = serializers.SerializerMethodField()
    bio = serializers.SerializerMethodField()
    course_count = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()

    def _profile(self, user):
        return getattr(user, "tutor_profile", None)

    def get_expertise(self, user):
        profile = self._profile(user)
        return profile.expertise if profile else ""

    def get_bio(self, user):
        profile = self._profile(user)
        return profile.bio if profile else ""

    def get_course_count(self, user):
        return user.courses_taught.filter(status=Course.Status.PUBLISHED).count()

    def get_student_count(self, user):
        """Distinct students enrolled across all of this tutor's courses so far."""
        return Enrollment.objects.filter(course__instructor=user).values("student").distinct().count()


def course_unlocked(context, course) -> bool:
    """Course.is_unlocked_for, cached per request so a whole outline costs one query."""
    request = context.get("request")
    cache = context.setdefault("_unlocked_courses", {})
    if course.pk not in cache:
        cache[course.pk] = course.is_unlocked_for(request.user if request else None)
    return cache[course.pk]


class LessonResourceSummarySerializer(serializers.ModelSerializer):
    """What every viewer of the outline sees about a session file (the file needs access)."""

    extension = serializers.CharField(read_only=True)

    class Meta:
        model = LessonResource
        fields = ["id", "title", "file_name", "file_size", "extension", "order"]


class MoreVideoSerializer(serializers.Serializer):
    id = serializers.RegexField(youtube.VIDEO_ID, error_messages={"invalid": "Give the 11-character YouTube video id."})
    title = serializers.CharField(max_length=200)
    channel = serializers.CharField(max_length=100, required=False, allow_blank=True, default="")

    def validate(self, attrs):
        attrs.setdefault("channel", "")  # a PATCH skips field defaults
        return attrs


class LessonSerializer(serializers.ModelSerializer):
    completed = serializers.SerializerMethodField()
    more_videos = MoreVideoSerializer(many=True, required=False)
    locked = serializers.SerializerMethodField()
    video_id = serializers.SerializerMethodField()
    resources = LessonResourceSummarySerializer(many=True, read_only=True)

    class Meta:
        model = Lesson
        fields = [
            "id", "module", "title", "content", "video_url", "video_id", "more_videos", "estimated_minutes", "order",
            "completed", "locked", "resources",
        ]

    def get_locked(self, obj):
        return not course_unlocked(self.context, obj.module.course)

    def get_video_id(self, obj):
        return youtube.video_id(obj.video_url)

    def validate_more_videos(self, value):
        if len(value) > 6:
            raise serializers.ValidationError("List at most 6 more videos per lesson.")
        return value

    def validate_video_url(self, value):
        # The model validator has already rejected non-YouTube links; store one canonical form.
        return youtube.watch_url(youtube.video_id(value)) if value else ""

    def to_representation(self, obj):
        data = super().to_representation(obj)
        if data["locked"]:
            data["content"] = data["video_url"] = ""
            data["video_id"] = None
            data["more_videos"] = []
        return data

    def get_completed(self, obj):
        user = self.context.get("request").user if self.context.get("request") else None
        if not user or not user.is_authenticated:
            return False
        return LessonProgress.objects.filter(student=user, lesson=obj, completed=True).exists()


class ToolSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=80)
    url = serializers.URLField(max_length=300)
    description = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")

    def validate_url(self, value):
        if not value.startswith("https://"):
            raise serializers.ValidationError("Use a secure https:// link.")
        return value

    def validate(self, attrs):
        # A PATCH skips field defaults, so fill description in here too.
        attrs.setdefault("description", "")
        return attrs


class ModuleSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    tools = ToolSerializer(many=True, required=False)

    class Meta:
        model = Module
        fields = ["id", "course", "title", "order", "tools", "lessons"]

    def validate_tools(self, value):
        if len(value) > 12:
            raise serializers.ValidationError("List at most 12 tools per topic.")
        return value


class CourseListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        source="category", queryset=Category.objects.all(), write_only=True, required=False, allow_null=True
    )
    instructor = InstructorSerializer(read_only=True)
    discount_percent = serializers.IntegerField(read_only=True)
    lesson_count = serializers.IntegerField(read_only=True)
    student_count = serializers.IntegerField(read_only=True)
    is_enrolled = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            "id", "title", "slug", "description", "category", "category_id", "instructor",
            "thumbnail", "level", "status", "price", "original_price", "discount_percent",
            "class_hours", "duration_weeks", "lesson_count", "student_count", "is_enrolled", "created_at",
        ]
        read_only_fields = ["slug", "created_at"]

    def get_is_enrolled(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return obj.enrollments.filter(student=request.user).exists()

    def validate(self, attrs):
        price = attrs.get("price", getattr(self.instance, "price", 0))
        original = attrs.get("original_price", getattr(self.instance, "original_price", None))
        if original is not None and original < price:
            raise serializers.ValidationError({"original_price": "Original price must be at least the current price."})
        return attrs


class CourseDetailSerializer(CourseListSerializer):
    modules = ModuleSerializer(many=True, read_only=True)
    instructor = TutorInfoSerializer(read_only=True)
    certificate = serializers.SerializerMethodField()
    payment = serializers.SerializerMethodField()
    progress = serializers.SerializerMethodField()

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ["modules", "certificate", "payment", "progress"]

    def get_progress(self, obj):
        """The current user's way through the course (lessons, quizzes, tests), once enrolled."""
        request = self.context.get("request")
        if not request or not request.user.is_authenticated or not obj.enrollments.filter(student=request.user).exists():
            return None
        return obj.progress_for(request.user)

    def get_payment(self, obj):
        """The current user's latest unfinished or successful payment for this course, if any."""
        from payments.models import Payment
        from payments.serializers import PaymentSerializer

        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        payment = Payment.objects.filter(student=request.user, course=obj).exclude(status=Payment.Status.FAILED).first()
        return PaymentSerializer(payment).data if payment else None

    def get_certificate(self, obj):
        """The current user's certificate code for this course, once earned."""
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        return Certificate.objects.filter(student=request.user, course=obj).values_list("code", flat=True).first()


class CertificateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Certificate
        fields = [
            "code", "course", "student_name", "course_title", "instructor_name",
            "class_hours", "duration_weeks", "issued_at",
        ]


class PublicCourseSerializer(serializers.ModelSerializer):
    """Card-level teaser for visitors: no description, syllabus or lesson content."""

    category = CategorySerializer(read_only=True)
    instructor = InstructorSerializer(read_only=True)
    discount_percent = serializers.IntegerField(read_only=True)
    lesson_count = serializers.IntegerField(read_only=True)
    student_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = [
            "id", "title", "category", "instructor", "thumbnail", "level", "price",
            "original_price", "discount_percent", "class_hours", "duration_weeks", "lesson_count", "student_count",
        ]


class EnrollmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Enrollment
        fields = ["id", "course", "enrolled_at"]


class LessonResourceSerializer(serializers.ModelSerializer):
    """Files attached to a lesson. Metadata only: the file itself comes from the download action."""

    # Declared explicitly, so the model field's validators must be repeated here.
    file = serializers.FileField(write_only=True, validators=[validate_resource_upload])
    title = serializers.CharField(max_length=160, required=False, allow_blank=True)
    extension = serializers.CharField(read_only=True)

    class Meta:
        model = LessonResource
        fields = ["id", "lesson", "title", "file", "file_name", "file_size", "extension", "order", "download_count", "created_at"]
        read_only_fields = ["file_name", "file_size", "download_count", "created_at"]

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None and not isinstance(self.instance, (list, tuple)) and hasattr(self.instance, "pk"):
            fields["lesson"].read_only = True  # a file can't be moved to another lesson
            fields["file"].required = False
        return fields

    def validate(self, attrs):
        upload = attrs.get("file")
        if upload and self.instance is not None:
            raise serializers.ValidationError({"file": "To replace a file, delete it and upload the new one."})
        if upload:
            name = clean_filename(upload.name)
            attrs["file_name"] = name
            attrs["file_size"] = upload.size
            if not attrs.get("title"):
                attrs["title"] = os.path.splitext(name)[0][:160] or "Session file"
        elif self.instance is None:
            raise serializers.ValidationError({"file": "Choose a file to upload."})
        return attrs

    def update(self, instance, validated_data):
        for field in ("title", "order"):
            if field in validated_data:
                setattr(instance, field, validated_data[field])
        try:
            # update_fields makes Django UPDATE only: a row deleted meanwhile is not re-inserted.
            # The savepoint keeps the request's transaction usable if that happens (PostgreSQL).
            with transaction.atomic():
                instance.save(update_fields=[f for f in ("title", "order") if f in validated_data] or ["title"])
        except DatabaseError:
            if not LessonResource.objects.filter(pk=instance.pk).exists():
                raise NotFound("This file was deleted.") from None
            raise  # a real database problem, not a deleted row
        return instance


def clean_filename(name: str) -> str:
    """Keep the original name readable but safe for a Content-Disposition header."""
    base = os.path.basename(name or "").replace("\\", "/").rsplit("/", 1)[-1]
    base = "".join(ch for ch in base if ch.isprintable() and ch not in '"<>|*?:')
    stem, ext = os.path.splitext(base)
    return (stem.strip()[: 160 - len(ext)] or "file") + ext.lower()
