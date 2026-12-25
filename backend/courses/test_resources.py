"""Session files (lesson resources) that students download during a lesson."""
import shutil
import tempfile
import time
from unittest.mock import patch

from django.core import signing
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from accounts.models import User
from edumind.storage import CloudinaryMediaStorage, CloudinaryPrivateStorage, PrivateFileSystemStorage

from .models import Course, Enrollment, Lesson, LessonResource, Module

PDF = b"%PDF-1.7\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"
DOCX = b"PK\x03\x04" + b"\x00" * 60


class CloudinaryMediaStorageStub(CloudinaryMediaStorage):
    """Passes the command's "is Cloudinary configured" check without any network call."""

    def _save(self, name, content):
        raise AssertionError("public storage must not be used for session files")


def upload(name="Week 1 slides.pdf", data=PDF, content_type="application/pdf"):
    return SimpleUploadedFile(name, data, content_type=content_type)


class LessonResourceTests(APITestCase):
    def setUp(self):
        self.private_dir = tempfile.mkdtemp()
        override = override_settings(PRIVATE_MEDIA_ROOT=self.private_dir)
        override.enable()
        self.addCleanup(override.disable)
        self.addCleanup(shutil.rmtree, self.private_dir, ignore_errors=True)

        self.tutor = User.objects.create_user(email="t@example.com", password="x", role="tutor")
        self.other_tutor = User.objects.create_user(email="t2@example.com", password="x", role="tutor")
        self.admin = User.objects.create_user(email="a@example.com", password="x", role="admin")
        self.student = User.objects.create_user(email="s@example.com", password="x", email_verified=True)
        self.outsider = User.objects.create_user(email="o@example.com", password="x", email_verified=True)
        self.course = Course.objects.create(title="Algebra", instructor=self.tutor, status="published", price=20)
        module = Module.objects.create(course=self.course, title="Week 1")
        self.lesson = Lesson.objects.create(module=module, title="Linear equations", video_url="https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        Enrollment.objects.create(student=self.student, course=self.course)

    def add_file(self, user=None, **kwargs):
        self.client.force_authenticate(user or self.tutor)
        return self.client.post(reverse("lesson-resource-list"), {"lesson": self.lesson.id, "file": upload(**kwargs)}, format="multipart")

    # --- uploading -------------------------------------------------------------------
    def test_course_owner_uploads_a_session_file(self):
        res = self.add_file()
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(res.data["title"], "Week 1 slides")
        self.assertEqual(res.data["file_name"], "Week 1 slides.pdf")
        self.assertEqual(res.data["file_size"], len(PDF))
        self.assertEqual(res.data["extension"], "pdf")
        self.assertNotIn("file", res.data)  # no storage path or URL is ever returned
        resource = LessonResource.objects.get()
        self.assertEqual(resource.uploaded_by, self.tutor)
        self.assertEqual(resource.content_type, "application/pdf")
        self.assertTrue(resource.file.name.startswith(f"lesson_resources/{self.lesson.id}/week-1-slides-"))

    def test_only_the_owner_or_an_admin_can_upload(self):
        self.assertEqual(self.add_file(self.student).status_code, 403)
        self.assertEqual(self.add_file(self.other_tutor).status_code, 403)
        self.assertEqual(self.add_file(self.admin).status_code, 201)

    def test_rejects_disallowed_types_spoofed_contents_and_large_files(self):
        res = self.add_file(name="setup.exe", data=b"MZ\x90\x00", content_type="application/octet-stream")
        self.assertEqual(res.status_code, 400)
        self.assertIn("isn't allowed", str(res.data))
        self.assertEqual(self.add_file(name="page.html", data=b"<script>", content_type="text/html").status_code, 400)
        res = self.add_file(name="notes.pdf", data=b"<html>not a pdf</html>")
        self.assertEqual(res.status_code, 400)
        self.assertIn("don't match", str(res.data))
        self.assertEqual(self.add_file(name="empty.txt", data=b"", content_type="text/plain").status_code, 400)
        with override_settings(LESSON_RESOURCE_MAX_MB=1):
            # refused from the declared size before the body is read
            self.assertEqual(self.add_file(data=PDF + b"0" * (2 * 1024 * 1024)).status_code, 413)
            # just over the limit (within the form allowance): stopped while streaming
            res = self.add_file(data=PDF + b"0" * (1024 * 1024))
            self.assertEqual(res.status_code, 413)
            self.assertIn("too large", str(res.data))
        self.assertEqual(self.add_file(name="worksheet.docx", data=DOCX).status_code, 201)
        self.assertEqual(self.add_file(name="notes.md", data=b"# Notes\n- x = 2", content_type="text/markdown").status_code, 201)

    def test_files_larger_than_the_general_request_limit_upload_fine(self):
        # DATA_UPLOAD_MAX_MEMORY_SIZE (5 MB) doesn't count file data, so the 10 MB file limit applies.
        res = self.add_file(name="big.pdf", data=PDF + b"0" * (7 * 1024 * 1024))
        self.assertEqual(res.status_code, 201, res.data)
        self.assertGreater(res.data["file_size"], 7 * 1024 * 1024)

    def test_file_names_are_sanitised(self):
        res = self.add_file(name='../../etc/"evil"<name>.PDF')
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(res.data["file_name"], "evilname.pdf")

    def test_per_lesson_file_limit(self):
        with override_settings(LESSON_RESOURCES_PER_LESSON=2):
            self.assertEqual(self.add_file().status_code, 201)
            self.assertEqual(self.add_file().status_code, 201)
            self.assertEqual(self.add_file().status_code, 400)

    def test_owner_renames_and_deletes_and_the_stored_file_is_removed(self):
        rid = self.add_file().data["id"]
        resource = LessonResource.objects.get(pk=rid)
        storage, name = resource.file.storage, resource.file.name
        self.assertTrue(storage.exists(name))
        url = reverse("lesson-resource-detail", args=[rid])
        self.client.force_authenticate(self.other_tutor)
        self.assertEqual(self.client.patch(url, {"title": "Hacked"}).status_code, 403)
        self.client.force_authenticate(self.tutor)
        self.assertEqual(self.client.patch(url, {"title": "Slides (final)"}).data["title"], "Slides (final)")
        with self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(storage.exists(name))

    def test_deleting_a_lesson_removes_its_files(self):
        self.add_file()
        resource = LessonResource.objects.get()
        storage, name = resource.file.storage, resource.file.name
        with self.captureOnCommitCallbacks(execute=True):
            self.lesson.delete()
        self.assertFalse(storage.exists(name))

    # --- listing ---------------------------------------------------------------------
    def test_lesson_and_course_show_the_file_list(self):
        self.add_file()
        self.client.force_authenticate(self.outsider)
        course = self.client.get(reverse("course-detail", args=[self.course.id])).data
        lesson = course["modules"][0]["lessons"][0]
        self.assertTrue(lesson["locked"])
        self.assertEqual(lesson["resources"][0]["file_name"], "Week 1 slides.pdf")  # visible like the outline...
        self.assertNotIn("file", lesson["resources"][0])
        res = self.client.get(reverse("lesson-resource-list"), {"lesson": self.lesson.id})
        self.assertEqual(len(res.data), 1)

    # --- downloading -----------------------------------------------------------------
    def download_link(self, user, rid=None):
        rid = rid or LessonResource.objects.order_by("id").first().id
        client = APIClient()
        client.force_authenticate(user)
        return client.post(reverse("lesson-resource-download", args=[rid]))

    def test_enrolled_student_downloads_the_file(self):
        self.add_file()
        res = self.download_link(self.student)
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["file_name"], "Week 1 slides.pdf")
        self.assertEqual(res.data["expires_in"], 300)
        file_res = APIClient().get(res.data["url"])  # a plain link: no JWT needed, the token is the credential
        self.assertEqual(file_res.status_code, 200)
        self.assertEqual(b"".join(file_res.streaming_content), PDF)
        self.assertIn('attachment; filename="Week 1 slides.pdf"', file_res["Content-Disposition"])
        self.assertEqual(file_res["Content-Type"], "application/pdf")
        self.assertEqual(file_res["X-Content-Type-Options"], "nosniff")
        self.assertEqual(LessonResource.objects.get().download_count, 1)

    def test_owner_and_admin_can_download_but_not_unenrolled_users(self):
        self.add_file()
        self.assertEqual(self.download_link(self.tutor).status_code, 200)
        self.assertEqual(self.download_link(self.admin).status_code, 200)
        res = self.download_link(self.outsider)
        self.assertEqual(res.status_code, 403)
        self.assertIn("Enroll", res.data["detail"])
        self.assertEqual(APIClient().post(reverse("lesson-resource-download", args=[LessonResource.objects.get().id])).status_code, 401)

    def test_download_links_expire_and_cannot_be_reused_for_other_files_or_after_unenrolling(self):
        self.add_file()
        self.add_file(name="second.pdf")
        first, second = LessonResource.objects.order_by("id")
        url = self.download_link(self.student).data["url"]
        self.assertEqual(APIClient().get(url).status_code, 200)
        # swap the file id in the link
        forged = url.replace(f"/lesson-resources/{first.id}/", f"/lesson-resources/{second.id}/")
        self.assertEqual(APIClient().get(forged).status_code, 403)
        # tampered or missing token
        self.assertEqual(APIClient().get(url[:-3] + "abc").status_code, 403)
        self.assertEqual(APIClient().get(reverse("lesson-resource-file", args=[first.id])).status_code, 403)
        # expired
        with patch("django.core.signing.time.time", return_value=time.time() + 301):
            self.assertEqual(APIClient().get(url).status_code, 403)
        # access is checked again when the file is fetched
        Enrollment.objects.filter(student=self.student).delete()
        self.assertEqual(APIClient().get(url).status_code, 404)

    def test_files_are_never_publicly_served(self):
        self.add_file()
        resource = LessonResource.objects.get()
        self.assertEqual(resource.file.url, "")
        self.assertIsInstance(resource.file.storage, PrivateFileSystemStorage)
        self.assertTrue(resource.file.path.startswith(self.private_dir))

    def test_students_cannot_see_files_of_draft_courses(self):
        self.add_file()
        self.course.status = "draft"
        self.course.save()
        self.assertEqual(self.download_link(self.student).status_code, 404)

    # --- review fixes ------------------------------------------------------------------
    def test_unpublishing_a_course_closes_already_issued_links(self):
        self.add_file()
        url = self.download_link(self.student).data["url"]
        self.course.status = "draft"
        self.course.save()
        self.assertEqual(APIClient().get(url).status_code, 404)

    def test_replacing_a_file_by_patch_is_refused(self):
        rid = self.add_file().data["id"]
        res = self.client.patch(reverse("lesson-resource-detail", args=[rid]), {"file": upload(name="new.pdf")}, format="multipart")
        self.assertEqual(res.status_code, 400)
        self.assertIn("delete it and upload", str(res.data))
        self.assertEqual(LessonResource.objects.get().file_name, "Week 1 slides.pdf")

    def test_an_update_never_resurrects_a_deleted_file(self):
        from .serializers import LessonResourceSerializer
        self.add_file()
        resource = LessonResource.objects.get()
        serializer = LessonResourceSerializer(resource, data={"title": "Renamed"}, partial=True)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        LessonResource.objects.filter(pk=resource.pk).delete()
        from rest_framework.exceptions import NotFound
        with self.assertRaises(NotFound):
            serializer.save()
        self.assertFalse(LessonResource.objects.exists())

    def test_storage_errors_on_delete_do_not_fail_the_request(self):
        rid = self.add_file().data["id"]
        with patch.object(PrivateFileSystemStorage, "delete", side_effect=OSError("disk busy")), \
                self.assertLogs("courses.models", "ERROR"), self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.client.delete(reverse("lesson-resource-detail", args=[rid])).status_code, 204)
        self.assertFalse(LessonResource.objects.exists())

    def test_a_failed_database_save_removes_the_stored_file(self):
        from django.db import IntegrityError
        with patch.object(LessonResource, "save", side_effect=IntegrityError("boom")), self.assertLogs("django.request", "ERROR"):
            with self.assertRaises(IntegrityError):
                self.add_file()
        import os
        stored = [f for _, _, files in os.walk(self.private_dir) for f in files]
        self.assertEqual(stored, [])

    def test_files_stored_before_cloudinary_was_enabled_use_their_own_storage(self):
        self.add_file()
        resource = LessonResource.objects.get()
        LessonResource.objects.filter(pk=resource.pk).update(file="private:edumind/lesson_resources/1/abc/notes.pdf")
        with patch.object(CloudinaryPrivateStorage, "signed_download_url", return_value="https://api.cloudinary.com/x") as sign:
            res = self.download_link(self.student)
        self.assertEqual(res.data["url"], "https://api.cloudinary.com/x")
        sign.assert_called_once()
        LessonResource.objects.filter(pk=resource.pk).update(file=resource.file.name)  # a local name: streamed locally
        self.assertIn("/api/lesson-resources/", self.download_link(self.student).data["url"])

    def test_media_command_moves_local_session_files_to_private_cloudinary(self):
        from io import StringIO

        from django.core.management import call_command
        self.add_file()
        local = LessonResource.objects.get().file.name
        with patch("courses.management.commands.upload_media_to_cloudinary.default_storage", CloudinaryMediaStorageStub()), \
                patch.object(CloudinaryPrivateStorage, "save", return_value="private:edumind/x/notes.pdf") as save:
            call_command("upload_media_to_cloudinary", stdout=StringIO())
        save.assert_called_once()
        self.assertEqual(save.call_args.args[0], local)
        self.assertEqual(LessonResource.objects.get().file.name, "private:edumind/x/notes.pdf")


    # --- second review round -------------------------------------------------------------
    def test_the_upload_handler_stops_reading_at_the_limit(self):
        from . import uploads
        seen = []
        original = uploads.LessonFileSizeLimitHandler.__init__

        def spy(handler, *args, **kwargs):
            original(handler, *args, **kwargs)
            seen.append(handler)

        with override_settings(LESSON_RESOURCE_MAX_MB=1), patch.object(uploads.LessonFileSizeLimitHandler, "__init__", spy):
            res = self.add_file(data=PDF + b"0" * (1024 * 1024 + 10))
        self.assertEqual(res.status_code, 413)
        handler = seen[0]
        self.assertTrue(handler.exceeded)
        # It stopped within one chunk of the limit; the rest of the body was never read.
        self.assertLessEqual(handler.received, 1024 * 1024 + handler.chunk_size)
        self.assertFalse(LessonResource.objects.exists())
        self.assertEqual([f for _, _, files in __import__("os").walk(self.private_dir) for f in files], [])

    def test_a_retried_upload_returns_the_original_instead_of_a_duplicate(self):
        self.client.force_authenticate(self.tutor)
        url = reverse("lesson-resource-list")
        key = {"HTTP_IDEMPOTENCY_KEY": "3f9c2a7b-1d4e-4f80-9a11-0c2d3e4f5a6b"}
        first = self.client.post(url, {"lesson": self.lesson.id, "file": upload()}, format="multipart", **key)
        again = self.client.post(url, {"lesson": self.lesson.id, "file": upload()}, format="multipart", **key)
        self.assertEqual((first.status_code, again.status_code), (201, 200))
        self.assertEqual(first.data["id"], again.data["id"])
        self.assertEqual(LessonResource.objects.count(), 1)
        # a new attempt (new key) is a new file; a malformed key is refused
        other = self.client.post(url, {"lesson": self.lesson.id, "file": upload()}, format="multipart", HTTP_IDEMPOTENCY_KEY="a-different-key-123")
        self.assertEqual(other.status_code, 201)
        bad = self.client.post(url, {"lesson": self.lesson.id, "file": upload()}, format="multipart", HTTP_IDEMPOTENCY_KEY="no spaces!")
        self.assertEqual(bad.status_code, 400)
        # keys are per user: an admin reusing it doesn't get the tutor's file
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.post(url, {"lesson": self.lesson.id, "file": upload()}, format="multipart", **key).status_code, 201)

    def test_racing_retries_still_store_one_file(self):
        from .views import LessonResourceViewSet
        key = "race-key-0123456789"
        self.client.force_authenticate(self.tutor)
        first = self.client.post(reverse("lesson-resource-list"), {"lesson": self.lesson.id, "file": upload()},
                                 format="multipart", HTTP_IDEMPOTENCY_KEY=key)
        real = LessonResourceViewSet._existing_upload
        state = {"calls": 0}

        def lookup(view, k):
            # The second request's early lookup misses (the first hadn't committed yet)...
            state["calls"] += 1
            return None if state["calls"] == 1 else real(view, k)

        with patch.object(LessonResourceViewSet, "_existing_upload", lookup):
            second = self.client.post(reverse("lesson-resource-list"), {"lesson": self.lesson.id, "file": upload()},
                                      format="multipart", HTTP_IDEMPOTENCY_KEY=key)
        self.assertEqual(second.status_code, 200)  # ...so the unique constraint catches it
        self.assertEqual(second.data["id"], first.data["id"])
        self.assertEqual(LessonResource.objects.count(), 1)
        stored = [f for _, _, files in __import__("os").walk(self.private_dir) for f in files]
        self.assertEqual(len(stored), 1)  # the loser's stored copy was removed

    def test_failed_cleanup_after_a_failed_save_is_logged(self):
        from django.db import IntegrityError
        with patch.object(LessonResource, "save", side_effect=IntegrityError("boom")), \
                patch.object(PrivateFileSystemStorage, "delete", side_effect=OSError("disk busy")), \
                self.assertLogs("courses.views", "ERROR") as logs, self.assertLogs("django.request", "ERROR"):
            with self.assertRaises(IntegrityError):
                self.add_file()
        self.assertIn("Could not remove stored file lesson_resources/", logs.output[0])

    def test_media_command_removes_its_copy_when_the_row_changed_meanwhile(self):
        from io import StringIO

        from django.core.management import call_command
        self.add_file()
        resource = LessonResource.objects.get()

        def save_and_change(name, content):
            LessonResource.objects.filter(pk=resource.pk).update(file="lesson_resources/changed.pdf")  # e.g. a concurrent run
            return "private:edumind/x/copy.pdf"

        with patch("courses.management.commands.upload_media_to_cloudinary.default_storage", CloudinaryMediaStorageStub()), \
                patch.object(CloudinaryPrivateStorage, "save", side_effect=save_and_change), \
                patch.object(CloudinaryPrivateStorage, "delete") as delete:
            out = StringIO()
            call_command("upload_media_to_cloudinary", stdout=out)
        delete.assert_called_once_with("private:edumind/x/copy.pdf")
        self.assertIn("changed while uploading", out.getvalue())
        self.assertEqual(LessonResource.objects.get().file.name, "lesson_resources/changed.pdf")

    def test_warns_when_cloudinary_is_on_but_files_are_still_local(self):
        from django.core.checks import Tags, run_checks
        self.add_file()
        with override_settings(CLOUDINARY_URL="cloudinary://key:secret@demo"):
            ids = [m.id for m in run_checks(tags=[Tags.database], databases=["default"])]
            self.assertIn("courses.W002", ids)
            self.assertNotIn("courses.W002", [m.id for m in run_checks()])  # needs `check --database`
        LessonResource.objects.update(file="private:edumind/x/notes.pdf")
        with override_settings(CLOUDINARY_URL="cloudinary://key:secret@demo"):
            self.assertNotIn("courses.W002", [m.id for m in run_checks(tags=[Tags.database], databases=["default"])])

    def test_switching_on_cloudinary_keeps_existing_local_files_downloadable(self):
        from edumind.storage import private_resource_storage
        self.add_file()
        with override_settings(CLOUDINARY_URL="cloudinary://key:secret@demo", TESTING=False):
            self.assertIsInstance(private_resource_storage(), CloudinaryPrivateStorage)  # new uploads go to Cloudinary...
            with patch.object(CloudinaryPrivateStorage, "signed_download_url") as sign:
                link = self.download_link(self.student)
            sign.assert_not_called()  # ...but this local file is still served from local disk
            res = APIClient().get(link.data["url"])
        self.assertEqual(res.status_code, 200)
        self.assertEqual(b"".join(res.streaming_content), PDF)


    # --- third review round ------------------------------------------------------------
    def test_a_reused_key_only_replays_the_same_upload(self):
        other_lesson = Lesson.objects.create(module=self.lesson.module, title="Second session")
        self.client.force_authenticate(self.tutor)
        url, key = reverse("lesson-resource-list"), {"HTTP_IDEMPOTENCY_KEY": "retry-key-0123456789"}
        first = self.client.post(url, {"lesson": self.lesson.id, "title": "Slides", "file": upload()}, format="multipart", **key)
        self.assertEqual(first.status_code, 201)
        same = self.client.post(url, {"lesson": self.lesson.id, "title": "Slides", "file": upload()}, format="multipart", **key)
        self.assertEqual((same.status_code, same.data["id"]), (200, first.data["id"]))
        moved = self.client.post(url, {"lesson": other_lesson.id, "title": "Slides", "file": upload()}, format="multipart", **key)
        self.assertEqual(moved.status_code, 409)
        retitled = self.client.post(url, {"lesson": self.lesson.id, "title": "Notes", "file": upload()}, format="multipart", **key)
        self.assertEqual(retitled.status_code, 409)
        self.assertEqual(LessonResource.objects.count(), 1)
        self.assertFalse(other_lesson.resources.exists())

    def test_upload_key_column_has_a_database_default_for_rolling_deploys(self):
        from django.db import connection
        field = LessonResource._meta.get_field("upload_key")
        self.assertEqual(getattr(field.db_default, "value", field.db_default), "")
        with connection.cursor() as c:  # an insert that omits the column, as a not-yet-restarted worker would
            c.execute("INSERT INTO courses_lessonresource (lesson_id, title, file, file_name, file_size, content_type, "
                      "\"order\", download_count, created_at) VALUES (%s, 'x', 'f', 'f.pdf', 1, '', 0, 0, %s)",
                      [self.lesson.id, "2026-01-01 00:00:00"])
        self.assertEqual(LessonResource.objects.get(title="x").upload_key, "")

    def test_media_command_keeps_a_copy_the_row_may_already_point_to(self):
        from django.db import OperationalError
        from django.db.models.query import QuerySet

        from .management.commands.upload_media_to_cloudinary import Command
        self.add_file()
        resource = LessonResource.objects.get()
        real_update = QuerySet.update

        def update_then_fail(qs, **kwargs):
            real_update(qs, **kwargs)  # committed...
            raise OperationalError("connection lost")  # ...but the client never heard back

        storage = patch.object(CloudinaryPrivateStorage, "delete").start()
        self.addCleanup(patch.stopall)
        with patch.object(QuerySet, "update", update_then_fail), self.assertRaises(OperationalError):
            Command().repoint(LessonResource, resource.pk, "file", resource.file.name, "private:edumind/x/new.pdf", CloudinaryPrivateStorage())
        storage.assert_not_called()  # the row references it now, so it must stay

    def test_media_command_reports_cleanup_failures_without_hiding_the_original_error(self):
        from io import StringIO

        from django.db import OperationalError
        from django.db.models.query import QuerySet

        from .management.commands.upload_media_to_cloudinary import Command
        self.add_file()
        resource = LessonResource.objects.get()
        command = Command(stdout=StringIO(), stderr=StringIO())
        with patch.object(QuerySet, "update", side_effect=OperationalError("db down")), \
                patch.object(CloudinaryPrivateStorage, "delete", side_effect=OSError("cloud down")), \
                self.assertRaisesMessage(OperationalError, "db down"):
            command.repoint(LessonResource, resource.pk, "file", resource.file.name, "private:edumind/x/new.pdf", CloudinaryPrivateStorage())
        self.assertIn("private:edumind/x/new.pdf", command.stderr._out.getvalue())


class CloudinaryPrivateStorageTests(APITestCase):
    def setUp(self):
        import cloudinary
        cloudinary.config(cloud_name="demo", api_key="123", api_secret="secret")

    def test_uploads_privately_with_a_readable_file_name(self):
        storage = CloudinaryPrivateStorage()
        with patch("cloudinary.uploader.upload") as up:
            name = storage.save("lesson_resources/7/Week 1_slides.pdf", SimpleUploadedFile("Week 1_slides.pdf", PDF))
        kwargs = up.call_args.kwargs
        self.assertEqual((kwargs["resource_type"], kwargs["type"]), ("raw", "private"))
        self.assertRegex(name, r"^private:edumind/lesson_resources/7/[0-9a-f]{16}/week-1-slides\.pdf$")
        self.assertEqual(kwargs["public_id"], name.removeprefix("private:"))
        self.assertEqual(storage.url(name), "")
        with patch("cloudinary.uploader.destroy") as destroy:
            storage.delete(name)
        destroy.assert_called_once_with(name.removeprefix("private:"), resource_type="raw", type="private", invalidate=True)

    def test_download_links_carry_a_valid_signature_and_expiry(self):
        from urllib.parse import parse_qs, urlparse

        import cloudinary.utils
        name = "private:edumind/lesson_resources/7/3f9c2a7b1d4e6f80/week-1-slides.pdf"
        before = int(time.time())
        url = CloudinaryPrivateStorage().signed_download_url(name, expires_in=300)
        parsed = urlparse(url)
        self.assertEqual((parsed.scheme, parsed.netloc, parsed.path), ("https", "api.cloudinary.com", "/v1_1/demo/raw/download"))
        q = {k: v[0] for k, v in parse_qs(parsed.query).items()}
        self.assertEqual(q["public_id"], name.removeprefix("private:"))
        self.assertEqual(q["type"], "private")
        self.assertEqual(q["attachment"], "1")
        self.assertEqual(q["api_key"], "123")
        self.assertTrue(before + 300 <= int(q["expires_at"]) <= int(time.time()) + 300)
        signed = {k: v for k, v in q.items() if k not in ("signature", "api_key")}
        self.assertEqual(q["signature"], cloudinary.utils.api_sign_request(signed, "secret"))
        tampered = dict(signed, public_id="edumind/lesson_resources/8/other.pdf")
        self.assertNotEqual(q["signature"], cloudinary.utils.api_sign_request(tampered, "secret"))
