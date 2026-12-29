import logging
import secrets
from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.db.models import F
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils.text import slugify

from edumind.storage import private_resource_storage, storage_for_name

from .validators import RESOURCE_TYPES, resource_extension, validate_image_upload, validate_resource_upload
from .youtube import validate_youtube_url


class Category(models.Model):
    COLORS = ["orange", "purple", "green", "amber", "teal", "blue", "emerald", "pink"]

    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=70, unique=True)
    color = models.CharField(max_length=20, default="purple")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def save(self, *args, **kwargs):
        self.slug = self.slug or slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# A quiz or test counts as passed at this score or above.
PASS_PERCENT = 60


class Course(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="courses")
    instructor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="courses_taught")
    thumbnail = models.ImageField(upload_to="course_thumbnails/", blank=True, null=True, validators=[validate_image_upload])
    level = models.CharField(max_length=12, choices=Level.choices, default=Level.BEGINNER)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT, db_index=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    original_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    class_hours = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MaxValueValidator(1000)], help_text="Total hours of live online classes"
    )
    duration_weeks = models.PositiveSmallIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(104)],
        help_text="Weeks needed to complete the course",
    )
    is_ai_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "-created_at"])]
        constraints = [
            models.CheckConstraint(condition=models.Q(price__gte=0), name="course_price_non_negative"),
        ]

    @property
    def discount_percent(self) -> int:
        if self.original_price and self.original_price > self.price:
            return round((1 - self.price / self.original_price) * 100)
        return 0

    def is_unlocked_for(self, user) -> bool:
        """Lesson content and quiz questions are for enrolled students (who've paid, for
        paid courses), the course author and admins. Everyone else sees the outline only."""
        if not user or not user.is_authenticated:
            return False
        if user.is_platform_admin or self.instructor_id == user.id:
            return True
        return self.enrollments.filter(student=user).exists()

    def progress_for(self, student) -> dict:
        """How far a student is through the course. It's complete once every lesson is done and
        every test (e.g. the final test) has a submitted attempt scoring at least PASS_PERCENT.
        Topic quizzes are practice: they're counted here but don't hold back the certificate."""
        from quizzes.models import Quiz, QuizAttempt

        lessons_total = Lesson.objects.filter(module__course=self).count()
        lessons_done = LessonProgress.objects.filter(student=student, lesson__module__course=self, completed=True).count()
        kinds = dict(Quiz.objects.filter(course=self).values_list("id", "kind"))
        passed = set(
            QuizAttempt.objects.filter(student=student, quiz__course=self, submitted_at__isnull=False, max_score__gt=0)
            .alias(margin=F("score") * 100 - F("max_score") * PASS_PERCENT).filter(margin__gte=0)
            .values_list("quiz_id", flat=True)
        )
        tests = {q for q, kind in kinds.items() if kind == Quiz.Kind.TEST}
        quizzes = {q for q, kind in kinds.items() if kind == Quiz.Kind.QUIZ}
        return {
            "lessons_done": lessons_done, "lessons_total": lessons_total,
            "quizzes_passed": len(passed & quizzes), "quizzes_total": len(quizzes),
            "tests_passed": len(passed & tests), "tests_total": len(tests),
            "pass_percent": PASS_PERCENT,
            "complete": bool(lessons_total) and lessons_done >= lessons_total and tests <= passed,
        }

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:160] or "course"
            slug, n = base, 2
            while Course.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=160)
    order = models.PositiveIntegerField(default=0)
    # Software and resources this topic's lessons use: [{"name", "url", "description"}].
    tools = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class Lesson(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=160)
    content = models.TextField(blank=True, help_text="Markdown")
    video_url = models.URLField(
        blank=True, validators=[validate_youtube_url], help_text="Optional YouTube link played above the lesson",
    )
    # Further YouTube videos on the same subject, listed under the main one: [{"id", "title", "channel"}].
    more_videos = models.JSONField(default=list, blank=True)
    estimated_minutes = models.PositiveSmallIntegerField(default=10)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    @property
    def course(self):
        return self.module.course

    def __str__(self):
        return self.title


logger = logging.getLogger(__name__)


def lesson_resource_path(instance, filename):
    return f"lesson_resources/{instance.lesson_id or 'new'}/{filename}"


class LessonResource(models.Model):
    """A file attached to a lesson (study session) for enrolled students to download:
    slides, worksheets, notes, starter code... Stored privately; see LessonResourceViewSet.download."""

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="resources")
    title = models.CharField(max_length=160)
    file = models.FileField(
        upload_to=lesson_resource_path, storage=private_resource_storage, max_length=255,
        validators=[validate_resource_upload],
    )
    file_name = models.CharField(max_length=160, help_text="Original name, used for the download")
    file_size = models.PositiveIntegerField(default=0)
    content_type = models.CharField(max_length=100, blank=True)
    order = models.PositiveIntegerField(default=0)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+")
    download_count = models.PositiveIntegerField(default=0)
    # Client-generated key per upload attempt: a retried upload returns the original instead of a duplicate.
    upload_key = models.CharField(max_length=64, blank=True, default="", db_default="", editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["uploaded_by", "upload_key"], condition=~models.Q(upload_key=""), name="unique_resource_upload_key",
            ),
        ]

    @property
    def course(self):
        return self.lesson.module.course

    @property
    def extension(self) -> str:
        return resource_extension(self.file_name).lstrip(".")

    def save(self, *args, **kwargs):
        if self.file and not self.file_name:
            self.file_name = self.file.name.rsplit("/", 1)[-1]
        self.content_type = RESOURCE_TYPES.get(resource_extension(self.file_name), "application/octet-stream")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.file_name})"


@receiver(post_delete, sender=LessonResource)
def delete_resource_file(sender, instance, **kwargs):
    """Remove the stored file too (also when a lesson, module or course is deleted).
    Runs after the commit; a storage error is logged, never turned into a failed request."""
    if not instance.file:
        return
    name = instance.file.name

    def remove():
        try:
            storage_for_name(name).delete(name)
        except Exception:  # noqa: BLE001 - the row is already gone; keep the name for manual cleanup
            logger.exception("Could not delete stored lesson resource %s", name)

    transaction.on_commit(remove)


class Enrollment(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "course"], name="unique_enrollment")]


class LessonProgress(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="progress")
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_spent_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "lesson"], name="unique_lesson_progress")]
        indexes = [models.Index(fields=["student", "completed"])]


def certificate_code() -> str:
    return f"EDM-{secrets.token_hex(4).upper()}"


class Certificate(models.Model):
    """Issued once a student completes a course (every lesson, and a pass on its tests). Names are copied in so the
    certificate stays valid and readable even if the course or accounts change later."""

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="certificates")
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, related_name="certificates")
    code = models.CharField(max_length=20, unique=True, default=certificate_code, editable=False)
    student_name = models.CharField(max_length=160)
    course_title = models.CharField(max_length=160)
    instructor_name = models.CharField(max_length=160)
    class_hours = models.PositiveSmallIntegerField(null=True, blank=True)
    duration_weeks = models.PositiveSmallIntegerField(null=True, blank=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-issued_at"]
        constraints = [models.UniqueConstraint(fields=["student", "course"], name="unique_certificate")]

    @classmethod
    def issue_if_complete(cls, student, course):
        """Return the student's certificate for the course, issuing it if the course is now complete."""
        if not course.progress_for(student)["complete"]:
            return cls.objects.filter(student=student, course=course).first()
        cert, _ = cls.objects.get_or_create(
            student=student, course=course,
            defaults={
                "student_name": student.display_name, "course_title": course.title,
                "instructor_name": course.instructor.display_name,
                "class_hours": course.class_hours, "duration_weeks": course.duration_weeks,
            },
        )
        return cert

    def __str__(self):
        return f"{self.code} {self.course_title} ({self.student_name})"
