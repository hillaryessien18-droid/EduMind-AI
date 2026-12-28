from datetime import timedelta

from django.conf import settings
from django.core import signing
import logging
import re

from django.db import IntegrityError, transaction
from django.db.models import Count, F, Q, Sum
from django.http import FileResponse, Http404, HttpResponse
from django.urls import reverse
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import parsers, status, viewsets
from rest_framework import serializers as drf_serializers
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsOwnerTutorOrAdminOrReadOnly, IsTutorOrAdmin
from edumind.storage import CloudinaryPrivateStorage, storage_for_name
from payments.services import has_paid, send_enrollment_email

from . import notes_pdf
from .models import Category, Certificate, Course, Enrollment, Lesson, LessonProgress, LessonResource, Module
from .uploads import LessonFileSizeLimitHandler
from .serializers import (
    CategorySerializer,
    CertificateSerializer,
    CourseDetailSerializer,
    CourseListSerializer,
    InstructorSerializer,
    LessonResourceSerializer,
    LessonSerializer,
    ModuleSerializer,
    PublicCourseSerializer,
)


def notes_response(request, course, build, title):
    """A PDF download, only for users the course's lessons are unlocked for."""
    if not course.is_unlocked_for(request.user):
        return Response({"detail": "Enroll in this course to download its notes."}, status=status.HTTP_403_FORBIDDEN)
    response = HttpResponse(build(), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{notes_pdf.filename(title)}"'
    return response


def visible_courses(user):
    """Students see published courses; tutors also see their own drafts; admins see everything."""
    qs = Course.objects.select_related("category", "instructor")
    if user.is_platform_admin:
        return qs
    if user.is_tutor:
        return qs.filter(Q(status=Course.Status.PUBLISHED) | Q(instructor=user))
    return qs.filter(status=Course.Status.PUBLISHED)


class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    pagination_class = None

    def get_queryset(self):
        return Category.objects.annotate(course_count=Count("courses"))

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return super().get_permissions()
        return [IsTutorOrAdmin()]


class CourseViewSet(viewsets.ModelViewSet):
    """Course catalog / course manager.

    Query params: search, category (slug), author (user id), status (published|draft), mine=1
    """

    permission_classes = [IsOwnerTutorOrAdminOrReadOnly]

    def get_permissions(self):
        # Any signed-in user may enroll in (or leave) a course they can see;
        # the owner-only object permission applies to editing, not enrolling.
        if self.action in ("enroll", "authors"):
            return [IsAuthenticated()]
        perms = [p() for p in self.permission_classes]
        if self.action in ("create", "update", "partial_update", "destroy", "publish"):
            perms.append(IsTutorOrAdmin())
        return [IsAuthenticated(), *perms]

    def get_serializer_class(self):
        return CourseDetailSerializer if self.action == "retrieve" else CourseListSerializer

    def get_queryset(self):
        qs = visible_courses(self.request.user).annotate(
            lesson_count=Count("modules__lessons", distinct=True),
            student_count=Count("enrollments", distinct=True),
        )
        p = self.request.query_params
        if search := p.get("search", "").strip():
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))
        if category := p.get("category"):
            qs = qs.filter(category__slug=category)
        if author := p.get("author"):
            if author.isdigit():
                qs = qs.filter(instructor_id=int(author))
        if status_ := p.get("status"):
            qs = qs.filter(status=status_)
        if p.get("mine") == "1":
            qs = qs.filter(instructor=self.request.user)
        if p.get("enrolled") == "1":
            qs = qs.filter(enrollments__student=self.request.user)
        if self.action == "retrieve":
            qs = qs.prefetch_related("modules__lessons__resources")
        return qs.order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        course = self.get_object()
        course.status = (
            Course.Status.DRAFT if course.status == Course.Status.PUBLISHED else Course.Status.PUBLISHED
        )
        course.save(update_fields=["status", "updated_at"])
        return Response({"status": course.status})

    @action(detail=True, methods=["post", "delete"])
    def enroll(self, request, pk=None):
        course = self.get_object()
        if request.method == "DELETE":
            Enrollment.objects.filter(student=request.user, course=course).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        if course.status != Course.Status.PUBLISHED:
            return Response({"detail": "Course is not published."}, status=status.HTTP_400_BAD_REQUEST)
        user = request.user
        if not user.email_verified:
            return Response(
                {"detail": "Confirm your email address before enrolling."}, status=status.HTTP_403_FORBIDDEN
            )
        # Paid courses unlock only through a confirmed payment (see payments.services.mark_successful),
        # except for the course author and admins. Leaving and re-joining doesn't charge twice.
        exempt = user.is_platform_admin or course.instructor_id == user.id
        if course.price > 0 and not exempt and not has_paid(user, course):
            return Response(
                {"detail": "Pay for this course to enroll.", "payment_required": True},
                status=status.HTTP_402_PAYMENT_REQUIRED,
            )
        _, created = Enrollment.objects.get_or_create(student=user, course=course)
        if created and course.price <= 0:
            send_enrollment_email(user, course)
        return Response({"enrolled": True}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def notes(self, request, pk=None):
        """The whole course's notes as a PDF, for students who've unlocked it."""
        course = self.get_object()
        return notes_response(request, course, lambda: notes_pdf.course_pdf(course), course.title)

    @action(detail=False, methods=["get"])
    def authors(self, request):
        ids = visible_courses(request.user).values_list("instructor_id", flat=True).distinct()
        authors = User.objects.filter(id__in=ids).order_by("first_name")
        return Response(InstructorSerializer(authors, many=True).data)


class PublicCatalogView(APIView):
    """Landing-page teaser: a few published courses for visitors. The full catalog
    and course details stay behind registration."""

    PREVIEW_SIZE = 6
    permission_classes = [AllowAny]
    # Ignore tokens so a stale one can't turn a public read into a 401.
    authentication_classes = []

    def get(self, request):
        qs = Course.objects.filter(status=Course.Status.PUBLISHED)
        preview = (
            qs.select_related("category", "instructor")
            .annotate(
                lesson_count=Count("modules__lessons", distinct=True),
                student_count=Count("enrollments", distinct=True),
            )
            .order_by("-student_count", "-created_at")[: self.PREVIEW_SIZE]
        )
        return Response({
            "total_courses": qs.count(),
            "total_categories": qs.exclude(category=None).values("category").distinct().count(),
            "results": PublicCourseSerializer(preview, many=True, context={"request": request}).data,
        })


class ModuleViewSet(viewsets.ModelViewSet):
    serializer_class = ModuleSerializer
    pagination_class = None

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return super().get_permissions()
        return [IsTutorOrAdmin(), IsOwnerTutorOrAdminOrReadOnly()]

    def get_queryset(self):
        courses = visible_courses(self.request.user)
        qs = Module.objects.filter(course__in=courses).prefetch_related("lessons__resources")
        if course := self.request.query_params.get("course"):
            qs = qs.filter(course_id=course)
        return qs

    def perform_create(self, serializer):
        course = serializer.validated_data["course"]
        if not (self.request.user.is_platform_admin or course.instructor == self.request.user):
            raise PermissionDenied("You can only add modules to your own courses.")
        serializer.save()


class LessonViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer
    pagination_class = None

    def get_permissions(self):
        if self.action in ("list", "retrieve", "complete", "notes"):
            return super().get_permissions()
        return [IsTutorOrAdmin(), IsOwnerTutorOrAdminOrReadOnly()]

    def get_queryset(self):
        courses = visible_courses(self.request.user)
        return Lesson.objects.filter(module__course__in=courses).select_related("module__course").prefetch_related("resources")

    @action(detail=True, methods=["get"])
    def notes(self, request, pk=None):
        """This lesson's notes, video link and topic tools as a PDF."""
        lesson = self.get_object()
        return notes_response(request, lesson.course, lambda: notes_pdf.lesson_pdf(lesson), lesson.title)

    def perform_create(self, serializer):
        course = serializer.validated_data["module"].course
        if not (self.request.user.is_platform_admin or course.instructor == self.request.user):
            raise PermissionDenied("You can only add lessons to your own courses.")
        serializer.save()

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        lesson = self.get_object()
        if not Enrollment.objects.filter(student=request.user, course=lesson.course).exists():
            return Response({"detail": "Enroll in the course first."}, status=status.HTTP_403_FORBIDDEN)
        seconds = max(0, min(int(request.data.get("time_spent_seconds", 0) or 0), 6 * 3600))
        progress, _ = LessonProgress.objects.get_or_create(student=request.user, lesson=lesson)
        progress.completed = True
        progress.completed_at = progress.completed_at or timezone.now()
        progress.time_spent_seconds += seconds
        progress.save()
        certificate = Certificate.issue_if_complete(request.user, lesson.course)
        return Response({"completed": True, "certificate": certificate.code if certificate else None})


logger = logging.getLogger(__name__)
DOWNLOAD_SALT = "lesson-resource-download"
IDEMPOTENCY_KEY = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


class LessonResourceViewSet(viewsets.ModelViewSet):
    """Files students download during a lesson (study session).

    Anyone who can see the course sees the file list (like the outline); only enrolled students
    (paid, for paid courses), the course author and admins can download. Files are stored
    privately and handed out through short-lived links from the `download` action."""

    serializer_class = LessonResourceSerializer
    queryset = LessonResource.objects.none()  # typed path params for the API docs; real queryset below
    pagination_class = None
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]

    def get_permissions(self):
        if self.action in ("list", "retrieve", "download"):
            return super().get_permissions()
        return [IsTutorOrAdmin(), IsOwnerTutorOrAdminOrReadOnly()]

    def get_queryset(self):
        courses = visible_courses(self.request.user)
        qs = LessonResource.objects.filter(lesson__module__course__in=courses).select_related("lesson__module__course")
        if lesson := self.request.query_params.get("lesson"):
            qs = qs.filter(lesson_id=lesson) if lesson.isdigit() else qs.none()
        return qs

    def _existing_upload(self, key):
        return LessonResource.objects.filter(uploaded_by=self.request.user, upload_key=key).first() if key else None

    def create(self, request, *args, **kwargs):
        too_large = Response({"detail": f"File too large (max {settings.LESSON_RESOURCE_MAX_MB} MB)."},
                             status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
        file_limit = settings.LESSON_RESOURCE_MAX_MB * 1024 * 1024
        # 1. Refuse from the declared size, before any of the body is read.
        try:
            declared = int(request.META.get("CONTENT_LENGTH") or 0)
        except ValueError:
            declared = 0
        if declared > file_limit + 64 * 1024:  # file + multipart boundaries and form fields
            return too_large

        # 2. A retried upload (same Idempotency-Key) returns the original, without re-reading the file.
        key = request.headers.get("Idempotency-Key", "").strip()
        if key and not IDEMPOTENCY_KEY.match(key):
            return Response({"detail": "Invalid Idempotency-Key."}, status=status.HTTP_400_BAD_REQUEST)
        self._upload_key = key

        # 3. Stop reading the moment a file passes the limit (catches anything the declared size hid).
        #    Parsing happens when the serializer reads request.data; an aborted upload has no file
        #    and fails validation, which is answered as "too large" instead.
        limiter = LessonFileSizeLimitHandler(request._request, limit=file_limit)
        request._request.upload_handlers.insert(0, limiter)
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            if replay := self.perform_create_or_replay(serializer):
                return replay
            self.perform_create(serializer)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=self.get_success_headers(serializer.data))
        except drf_serializers.ValidationError:
            if limiter.exceeded:
                return too_large
            raise
        except IntegrityError:
            # Two identical retries raced; the other one won.
            if existing := self._existing_upload(key):
                return Response(self.get_serializer(existing).data, status=status.HTTP_200_OK)
            raise

    def perform_create_or_replay(self, serializer):
        """Replay a retried upload only if it is the same upload (same lesson and title)."""
        existing = self._existing_upload(getattr(self, "_upload_key", ""))
        if not existing:
            return None
        data = serializer.validated_data
        if existing.lesson_id == data["lesson"].id and existing.title == data["title"]:
            return Response(self.get_serializer(existing).data, status=status.HTTP_200_OK)
        return Response({"detail": "This Idempotency-Key was already used for a different upload."},
                        status=status.HTTP_409_CONFLICT)

    def perform_create(self, serializer):
        data = dict(serializer.validated_data)
        lesson = data["lesson"]
        if not (self.request.user.is_platform_admin or lesson.course.instructor == self.request.user):
            raise PermissionDenied("You can only add files to your own courses.")
        upload = data.pop("file")
        resource = LessonResource(**data, uploaded_by=self.request.user, upload_key=getattr(self, "_upload_key", ""))
        stored = False
        try:
            with transaction.atomic():
                # Lock the lesson so concurrent uploads can't both pass the limit.
                Lesson.objects.select_for_update().get(pk=lesson.pk)
                if LessonResource.objects.filter(lesson=lesson).count() >= settings.LESSON_RESOURCES_PER_LESSON:
                    raise drf_serializers.ValidationError(
                        f"A lesson can have at most {settings.LESSON_RESOURCES_PER_LESSON} files."
                    )
                resource.file.save(upload.name, upload, save=False)
                stored = True
                resource.save()
        except Exception:
            # Don't leave a stored file behind when the database row wasn't created.
            if stored:
                try:
                    resource.file.storage.delete(resource.file.name)
                except Exception:  # noqa: BLE001 - keep the original error; log the leftover for manual cleanup
                    logger.exception("Could not remove stored file %s after a failed upload", resource.file.name)
            raise
        serializer.instance = resource

    @extend_schema(request=None, responses=inline_serializer("ResourceDownloadLink", {
        "url": drf_serializers.URLField(), "file_name": drf_serializers.CharField(), "expires_in": drf_serializers.IntegerField(),
    }))
    @action(detail=True, methods=["post"])
    def download(self, request, pk=None):
        resource = self.get_object()
        if not resource.course.is_unlocked_for(request.user):
            return Response({"detail": "Enroll in this course to download its session files."}, status=status.HTTP_403_FORBIDDEN)
        LessonResource.objects.filter(pk=resource.pk).update(download_count=F("download_count") + 1)
        ttl = settings.LESSON_RESOURCE_LINK_SECONDS
        storage = storage_for_name(resource.file.name)
        if isinstance(storage, CloudinaryPrivateStorage):
            url = storage.signed_download_url(resource.file.name, expires_in=ttl)
        else:
            token = signing.TimestampSigner(salt=DOWNLOAD_SALT).sign(f"{resource.pk}:{request.user.pk}")
            url = request.build_absolute_uri(reverse("lesson-resource-file", args=[resource.pk])) + f"?token={token}"
        return Response({"url": url, "file_name": resource.file_name, "expires_in": ttl})


class LessonResourceFileView(APIView):
    """Streams a locally stored session file. The signed token from `download` is the
    credential (a plain link can't carry the JWT); it names the file and the user and expires."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(parameters=[OpenApiParameter("token", str, required=True)], responses={(200, "application/octet-stream"): OpenApiTypes.BINARY})
    def get(self, request, pk):
        try:
            value = signing.TimestampSigner(salt=DOWNLOAD_SALT).unsign(
                request.query_params.get("token", ""), max_age=settings.LESSON_RESOURCE_LINK_SECONDS,
            )
            resource_id, user_id = (int(v) for v in value.split(":"))
        except (signing.BadSignature, ValueError):
            return Response({"detail": "This download link is invalid or has expired. Go back and click the file again."},
                            status=status.HTTP_403_FORBIDDEN)
        if resource_id != int(pk):
            return Response({"detail": "This download link is invalid."}, status=status.HTTP_403_FORBIDDEN)
        user = User.objects.filter(pk=user_id, is_active=True).first()
        resource = (
            LessonResource.objects.select_related("lesson__module__course")
            .filter(pk=resource_id, lesson__module__course__in=visible_courses(user)).first()
            if user else None
        )  # visible_courses: a course unpublished since the link was issued is closed again
        if not resource or not resource.course.is_unlocked_for(user):
            raise Http404
        try:
            handle = storage_for_name(resource.file.name).open(resource.file.name, "rb")
        except FileNotFoundError:
            raise Http404
        response = FileResponse(handle, as_attachment=True, filename=resource.file_name, content_type=resource.content_type)
        response["X-Content-Type-Options"] = "nosniff"
        response["Cache-Control"] = "private, no-store"
        return response


class CertificateListView(APIView):
    """The signed-in user's certificates."""

    def get(self, request):
        certs = Certificate.objects.filter(student=request.user)
        return Response(CertificateSerializer(certs, many=True).data)


class CertificateVerifyView(APIView):
    """Public lookup by code, so anyone (e.g. an employer) can check a certificate is genuine."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, code):
        cert = Certificate.objects.filter(code=code.upper()).first()
        if not cert:
            return Response({"detail": "No certificate with this code."}, status=status.HTTP_404_NOT_FOUND)
        return Response(CertificateSerializer(cert).data)


class DashboardView(APIView):
    """All numbers come from the current user's real records."""

    @staticmethod
    def assessments(user, course):
        """The course's quizzes and tests with the student's attempt count and best score on each."""
        from quizzes.models import Quiz

        quizzes = Quiz.objects.filter(course=course).annotate(question_count=Count("questions", distinct=True))
        attempts = {}
        for a in user.quiz_attempts.filter(quiz__course=course, submitted_at__isnull=False):
            percent = round(a.score / a.max_score * 100) if a.max_score else 0
            best = attempts.setdefault(a.quiz_id, {"attempts": 0, "best_percent": 0})
            best["attempts"] += 1
            best["best_percent"] = max(best["best_percent"], percent)
        return [
            {
                "id": q.id, "title": q.title, "kind": q.kind, "question_count": q.question_count,
                "time_limit_minutes": q.time_limit_minutes,
                **attempts.get(q.id, {"attempts": 0, "best_percent": None}),
            }
            for q in quizzes.order_by("kind", "created_at")
        ]

    def get(self, request):
        user = request.user
        from quizzes.models import QuizAttempt
        from tutor.models import AIConversation

        enrollments = Enrollment.objects.filter(student=user).select_related("course")
        progress = LessonProgress.objects.filter(student=user, completed=True)
        certificates = dict(Certificate.objects.filter(student=user).values_list("course_id", "code"))
        courses = []
        for e in enrollments:
            total = Lesson.objects.filter(module__course=e.course).count()
            done = progress.filter(lesson__module__course=e.course).count()
            courses.append({
                "id": e.course_id, "title": e.course.title,
                "completed_lessons": done, "total_lessons": total,
                "percent": round(done / total * 100) if total else 0,
                "certificate": certificates.get(e.course_id),
                "assessments": self.assessments(user, e.course),
            })

        # Streak: consecutive days (ending today or yesterday) with a completed lesson.
        days = set(progress.exclude(completed_at=None).values_list("completed_at__date", flat=True))
        streak, day = 0, timezone.localdate()
        if day not in days:
            day -= timedelta(days=1)
        while day in days:
            streak += 1
            day -= timedelta(days=1)

        week_ago = timezone.now() - timedelta(days=7)
        weekly = []
        for i in range(6, -1, -1):
            d = timezone.localdate() - timedelta(days=i)
            secs = progress.filter(completed_at__date=d).aggregate(s=Sum("time_spent_seconds"))["s"] or 0
            weekly.append({"date": d.isoformat(), "minutes": round(secs / 60)})

        attempts = QuizAttempt.objects.filter(student=user, submitted_at__isnull=False)
        avg = attempts.aggregate(s=Sum("score"), m=Sum("max_score"))
        quiz_avg = round(avg["s"] / avg["m"] * 100) if avg["m"] else None

        convos = AIConversation.objects.filter(user=user).order_by("-updated_at")[:5]
        teaching = None
        if user.role in (User.Role.TUTOR, User.Role.ADMIN):
            teaching = {
                "courses": Course.objects.filter(instructor=user, status=Course.Status.PUBLISHED).count(),
                "students": Enrollment.objects.filter(course__instructor=user).values("student").distinct().count(),
            }
        return Response({
            "user": {"display_name": user.display_name, "role": user.role},
            "stats": {
                "enrolled_courses": enrollments.count(),
                "completed_lessons": progress.count(),
                "learning_minutes": round((progress.aggregate(s=Sum("time_spent_seconds"))["s"] or 0) / 60),
                "lessons_this_week": progress.filter(completed_at__gte=week_ago).count(),
                "streak_days": streak,
                "quiz_average": quiz_avg,
                "quizzes_taken": attempts.count(),
            },
            "courses": courses,
            "weekly_activity": weekly,
            "recent_conversations": [{"id": c.id, "title": c.title, "updated_at": c.updated_at} for c in convos],
            "certificates": CertificateSerializer(Certificate.objects.filter(student=user), many=True).data,
            "teaching": teaching,
        })
