from rest_framework import serializers

from . import youtube
from .models import Category, Certificate, Course, Enrollment, Lesson, LessonProgress, Module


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


class LessonSerializer(serializers.ModelSerializer):
    completed = serializers.SerializerMethodField()
    locked = serializers.SerializerMethodField()
    video_id = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            "id", "module", "title", "content", "video_url", "video_id", "estimated_minutes", "order", "completed", "locked",
        ]

    def get_locked(self, obj):
        return not course_unlocked(self.context, obj.module.course)

    def get_video_id(self, obj):
        return youtube.video_id(obj.video_url)

    def validate_video_url(self, value):
        # The model validator has already rejected non-YouTube links; store one canonical form.
        return youtube.watch_url(youtube.video_id(value)) if value else ""

    def to_representation(self, obj):
        data = super().to_representation(obj)
        if data["locked"]:
            data["content"] = data["video_url"] = ""
            data["video_id"] = None
        return data

    def get_completed(self, obj):
        user = self.context.get("request").user if self.context.get("request") else None
        if not user or not user.is_authenticated:
            return False
        return LessonProgress.objects.filter(student=user, lesson=obj, completed=True).exists()


class ModuleSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = ["id", "course", "title", "order", "lessons"]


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

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ["modules", "certificate", "payment"]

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
